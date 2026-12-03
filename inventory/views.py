from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.db.models import Q
import json

from .models import Item, ServiceRepair, RMA, TradeIn
from .forms import ItemForm
from datetime import date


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


# ----------------------------
# 🔍 Global Search
# ----------------------------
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


# ----------------------------
# 📱 QR Code Scanner (NEW)
# ----------------------------
@login_required
def qr_scan_view(request):
    """
    Standalone QR Code Scanner page - accessible from sidebar.
    Shows results like global search.
    """
    return render(request, 'inventory/qr_scan.html')


@login_required
def qr_scan_process(request):
    """
    Process scanned QR code and return results (AJAX endpoint).
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid request method'})
    
    try:
        qr_data_json = request.POST.get('qr_data', '{}')
        qr_data = json.loads(qr_data_json)
        
        model_type = qr_data.get('model', '')
        serial_number = qr_data.get('serial_number', '')
        
        found_item = None
        edit_url = None
        
        # Search for the item in the appropriate model
        if model_type == 'Item':
            found_item = Item.objects.filter(serial_number=serial_number).first()
            if found_item:
                edit_url = f'/admin/inventory/item/{found_item.pk}/change/'
        elif model_type == 'ServiceRepair':
            found_item = ServiceRepair.objects.filter(serial_number=serial_number).first()
            if found_item:
                edit_url = f'/admin/inventory/servicerepair/{found_item.pk}/change/'
        elif model_type == 'RMA':
            rma_number = qr_data.get('rma_number', '')
            if rma_number:
                found_item = RMA.objects.filter(rma_number=rma_number).first()
            else:
                found_item = RMA.objects.filter(serial_number=serial_number).first()
            if found_item:
                edit_url = f'/admin/inventory/rma/{found_item.pk}/change/'
        elif model_type == 'TradeIn':
            found_item = TradeIn.objects.filter(serial_number=serial_number).first()
            if found_item:
                edit_url = f'/admin/inventory/tradein/{found_item.pk}/change/'
        
        if found_item:
            return JsonResponse({
                'success': True,
                'found': True,
                'model_type': model_type,
                'serial_number': serial_number,
                'edit_url': edit_url,
                'data': qr_data
            })
        else:
            return JsonResponse({
                'success': True,
                'found': False,
                'data': qr_data,
                'message': f'{model_type} with serial number {serial_number} not found in database.'
            })
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid QR code format. Make sure this QR code was generated by the system.'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error processing QR code: {str(e)}'
        })