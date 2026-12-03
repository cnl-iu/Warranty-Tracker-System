from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.sessions.models import Session
from django.utils import timezone

from .models import Item
from .forms_backup import ItemForm


from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Item, ServiceRepair, RMA, TradeIn

# ----------------------------
# 🏠 Home: Warranty Checker
# ----------------------------
def index(request):
    if request.method == 'POST':
        serial = request.POST.get('serial_number')
        item = Item.objects.filter(serial_number=serial).first()
        if item:
            status = "Active" if item.is_under_warranty() else "Expired"
            return render(request, 'inventory/result.html', {'item': item, 'warranty_status': status})
        else:
            messages.error(request, 'Item not found.')
            return redirect('index')
    return render(request, 'inventory/index.html')


# ----------------------------
# ➕ Add Item
# ----------------------------
def add_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item added successfully!')
            return redirect('index')
    else:
        form = ItemForm()
    return render(request, 'inventory/add_item.html', {'form': form})


# ----------------------------
# 📦 Inventory List
# ----------------------------
def inventory_list(request):
    items = Item.objects.all().order_by('warranty_expiry')
    return render(request, 'inventory/inventory_list.html', {'items': items})


# ----------------------------
# 🚫 Permission Denied
# ----------------------------
def permission_denied_view(request, exception=None):
    return render(request, "403.html", status=403)


# ----------------------------
# 🔐 Session Check (multi-login detection)
# ----------------------------
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.http import JsonResponse

def session_check(request):
    """
    Used by JS (force_logout_popup.js) to detect multi-login.
    Returns {multi_login: true} if another session is active.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"multi_login": True})

    current_session_key = request.session.session_key
    user_id = str(request.user.id)

    sessions = Session.objects.filter(expire_date__gte=timezone.now())
    active_sessions = [
        s.session_key for s in sessions if s.get_decoded().get("_auth_user_id") == user_id
    ]

    # If more than one session exists, multi-login occurred
    multi_login = len(active_sessions) > 1 and current_session_key in active_sessions

    return JsonResponse({"multi_login": multi_login})

@login_required
def global_search(request):
    query = request.GET.get('q', '').strip()

    items = Item.objects.none()
    service_repairs = ServiceRepair.objects.none()
    rma_records = RMA.objects.none()
    trade_ins = TradeIn.objects.none()

    total_results = 0

    if query:
        # 🔎 Search Items
        items = Item.objects.filter(
            Q(serial_number__icontains=query) |
            Q(model_name__icontains=query) |
            Q(category__icontains=query) |
            Q(company__icontains=query)
        )

        # 🔎 Search Service Repairs
        service_repairs = ServiceRepair.objects.filter(
            Q(serial_number__icontains=query) |
            Q(unit_model__icontains=query) |
            Q(company__icontains=query) |
            Q(status__icontains=query)
        )

        # 🔎 Search RMA Records
        rma_records = RMA.objects.filter(
            Q(rma_number__icontains=query) |
            Q(serial_number__icontains=query) |
            Q(unit_model__icontains=query) |
            Q(company__icontains=query) |
            Q(customer_name__icontains=query)
        )

        # 🔎 Search Trade-Ins
        trade_ins = TradeIn.objects.filter(
            Q(serial_number__icontains=query) |
            Q(model_name__icontains=query) |
            Q(company__icontains=query) |
            Q(status__icontains=query)
        )

        # ✅ Safe because they are QuerySets
        total_results = (
            items.count() +
            service_repairs.count() +
            rma_records.count() +
            trade_ins.count()
        )

    context = {
        'query': query,
        'items': items,
        'service_repairs': service_repairs,
        'rma_records': rma_records,
        'trade_ins': trade_ins,
        'total_results': total_results,
    }

    return render(request, 'inventory/global_search.html', context)
