from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.admin.models import LogEntry
from django.http import HttpResponse
from django.utils.html import format_html
from django.utils import timezone
from django.conf import settings
from datetime import date, timedelta
from io import BytesIO
import csv
import os

from .models import Item

# PDF tools
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
)
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen import canvas
from .models import ServiceRepair, ServiceRepairImage, ServiceRepairFile
from .models import TradeIn, TradeInImage, TradeInFile, Item
from .models import RMA, RMAImage, RMAFile  # ✅ Import RMA models
from .mixins import MaintenanceAdminMixin

# ------------------------------
# ⚙️ CONFIGURATION (from settings)
# ------------------------------
DEFAULT_VISIBLE_TO = "staff_and_superuser"
VISIBLE_TO = getattr(settings, "WARRANTY_POPUP_VISIBLE_TO", DEFAULT_VISIBLE_TO)


# ------------------------------
# INLINE: Images for RMA
# ------------------------------
class RMAImageInline(admin.TabularInline):
    model = RMAImage
    extra = 0
    readonly_fields = ('preview', 'delete_icon')
    fields = ('preview', 'image', 'delete_icon')

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:100px; max-width:150px;"/>',
                obj.image.url
            )
        return "-"
    preview.short_description = "Preview"

    def delete_icon(self, obj):
        return format_html('<span class="trash-icon" style="cursor:pointer;color:red;">🗑️</span>')
    delete_icon.short_description = "Delete"


# ------------------------------
# INLINE: Files for RMA
# ------------------------------
class RMAFileInline(admin.TabularInline):
    model = RMAFile
    extra = 0
    readonly_fields = ('file_preview', 'delete_icon')
    fields = ('file', 'file_preview', 'delete_icon')

    def file_preview(self, obj):
        if obj.file:
            if str(obj.file).lower().endswith(".pdf"):
                return format_html(
                    '<a href="{}" target="_blank">📄 {}</a>', obj.file.url, obj.file.name.split("/")[-1]
                )
        return "-"
    file_preview.short_description = "Preview"

    def delete_icon(self, obj):
        return format_html('<span class="trash-icon" style="cursor:pointer;color:red;">🗑️</span>')
    delete_icon.short_description = "Delete"


# ------------------------------
# ADMIN: RMA
# ------------------------------
@admin.register(RMA)
class RMAAdmin(MaintenanceAdminMixin, admin.ModelAdmin):
    list_display = (
        "rma_number",
        "unit_model",
        "serial_number",
        "company",
        "customer_name",
        "status",
        "received_date",
        "date_release",
        "prepared_by",
    )
    list_filter = ("status", "received_date", "company")
    search_fields = ("rma_number", "unit_model", "serial_number", "customer_name", "head_no", "company")
    ordering = ("-received_date",)
    readonly_fields = ("rma_number", "prepared_by", "created_at", "updated_at")

    fieldsets = (
        ("RMA Information", {
            "fields": ("rma_number", "customer_name", "customer_contact", "company")
        }),
        ("Unit Details", {
            "fields": ("unit_model", "serial_number", "head_no", "issue_problem")
        }),
        ("Service Details", {
            "fields": ("parts_replaced", "action_taken")
        }),
        ("Dates & Status", {
            "fields": ("received_date", "date_release", "status", "prepared_by")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-fill prepared_by with logged-in user's full name"""
        if not change:  # Only on creation
            # Get first name and last name
            first_name = request.user.first_name
            last_name = request.user.last_name
            
            # If both names exist, use "FirstName LastName"
            if first_name and last_name:
                obj.prepared_by = f"{first_name} {last_name}"
            # If only first name exists
            elif first_name:
                obj.prepared_by = first_name
            # If only last name exists
            elif last_name:
                obj.prepared_by = last_name
            # Fallback to username if no names are set
            else:
                obj.prepared_by = request.user.username
        super().save_model(request, obj, form, change)

    inlines = [RMAImageInline, RMAFileInline]

    class Media:
        js = ("inventory/js/service_repair_inline.js",)
        css = {
            "all": ("inventory/css/service_repair_inline.css",)
        }
    
    # Export to CSV
    actions = ["export_rma_to_csv"]

    @admin.action(description="📤 Export selected RMA records to CSV")
    def export_rma_to_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="rma_records.csv"'
        writer = csv.writer(response)

        writer.writerow([
            "RMA Number", "Unit Model", "Serial Number", "Head No.", "Company",
            "Customer Name", "Customer Contact", "Issue/Problem", "Parts Replaced", 
            "Action Taken", "Received Date", "Date Release", "Status", "Prepared By"
        ])

        for rma in queryset:
            writer.writerow([
                rma.rma_number or "",
                rma.unit_model,
                rma.serial_number,
                rma.head_no or "",
                rma.company or "",
                rma.customer_name or "",
                rma.customer_contact or "",
                rma.issue_problem,
                rma.parts_replaced or "",
                rma.action_taken or "",
                rma.received_date.strftime("%m-%d-%Y") if rma.received_date else "",
                rma.date_release.strftime("%m-%d-%Y") if rma.date_release else "",
                rma.status,
                rma.prepared_by or "",
            ])

        return response


# ------------------------------
# INLINE: Images for TradeIn
# ------------------------------
class TradeInImageInline(admin.TabularInline):
    model = TradeInImage
    extra = 1
    readonly_fields = ("image_preview",)
    fields = ("image", "image_preview",)
    can_delete = True

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" style="object-fit:cover;"/>', obj.image.url)
        return "-"
    image_preview.short_description = "Preview"


# ------------------------------
# INLINE: Files for TradeIn
# ------------------------------
class TradeInFileInline(admin.TabularInline):
    model = TradeInFile
    extra = 1
    readonly_fields = ("file_link",)
    fields = ("file", "file_link",)
    can_delete = True

    def file_link(self, obj):
        if obj.file:
            return format_html('<a href="{}" target="_blank">View PDF</a>', obj.file.url)
        return "-"
    file_link.short_description = "PDF Preview"


# ------------------------------
# ADMIN: TradeIn
# ------------------------------
@admin.register(TradeIn)
class TradeInAdmin(MaintenanceAdminMixin,admin.ModelAdmin):
    list_display = (
        "model_name",
        "serial_number",
        "company",
        "head_no",
        "trade_in_date",
        "status",
        "prepared_by",
    )
    list_filter = ("status", "trade_in_date", "company")
    search_fields = ("model_name", "serial_number", "company", "head_no")
    ordering = ("-trade_in_date",)
    readonly_fields = ("prepared_by", "created_at", "updated_at")

    fieldsets = (
        ("Core Information", {
            "fields": ("model_name", "company", "serial_number", "head_no", "accessories", "issue_problem", "unit_replace", "remarks")
        }),
        ("Dates & Status", {
            "fields": ("trade_in_date", "status", "prepared_by")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def save_model(self, request, obj, form, change):
        """Auto-fill prepared_by with logged-in user's full name"""
        if not change:  # Only on creation
            # Get first name and last name
            first_name = request.user.first_name
            last_name = request.user.last_name
            
            # If both names exist, use "FirstName LastName"
            if first_name and last_name:
                obj.prepared_by = f"{first_name} {last_name}"
            # If only first name exists
            elif first_name:
                obj.prepared_by = first_name
            # If only last name exists
            elif last_name:
                obj.prepared_by = last_name
            # Fallback to username if no names are set
            else:
                obj.prepared_by = request.user.username
        super().save_model(request, obj, form, change)

    inlines = [TradeInImageInline, TradeInFileInline]

    class Media:
        css = {
            "all": ("inventory/css/admin_custom.css",)
        }
        js = ("inventory/js/admin_custom.js",)


# ------------------------------
# ADMIN: ServiceRepair
# ------------------------------
class ServiceRepairImageInline(admin.TabularInline):
    model = ServiceRepairImage
    extra = 0
    readonly_fields = ('preview', 'delete_icon')
    fields = ('preview', 'image', 'delete_icon')

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:100px; max-width:150px;"/>',
                obj.image.url
            )
        return "-"
    preview.short_description = "Preview"

    def delete_icon(self, obj):
        return format_html('<span class="trash-icon" style="cursor:pointer;color:red;">🗑️</span>')
    delete_icon.short_description = "Delete"

# ------------------------------
# INLINE: Files
# ------------------------------
class ServiceRepairFileInline(admin.TabularInline):
    model = ServiceRepairFile
    extra = 0
    readonly_fields = ('file_preview', 'delete_icon')
    fields = ('file', 'file_preview', 'delete_icon')

    def file_preview(self, obj):
        if obj.file:
            if str(obj.file).lower().endswith(".pdf"):
                return format_html(
                    '<a href="{}" target="_blank">📄 {}</a>', obj.file.url, obj.file.name.split("/")[-1]
                )
        return "-"
    file_preview.short_description = "Preview"

    def delete_icon(self, obj):
        return format_html('<span class="trash-icon" style="cursor:pointer;color:red;">🗑️</span>')
    delete_icon.short_description = "Delete"

# ------------------------------
# ADMIN: ServiceRepair
# ------------------------------
@admin.register(ServiceRepair)
class ServiceRepairAdmin(MaintenanceAdminMixin,admin.ModelAdmin):
    list_display = (
        "unit_model",
        "serial_number",
        "company",
        "head_no",
        "status",
        "received_date",
        "date_release",
        "prepared_by",
    )
    list_filter = ("status", "received_date", "company")
    search_fields = ("unit_model", "serial_number", "head_no", "company")
    ordering = ("-received_date",)
    readonly_fields = ("prepared_by", "created_at", "updated_at")

    fieldsets = (
        ("Basic Information", {
            "fields": ("unit_model", "serial_number", "head_no", "company", "issue_problem")
        }),
        ("Service Details", {
            "fields": ("parts_replaced", "action_taken")
        }),
        ("Dates & Status", {
            "fields": ("received_date", "date_release", "status", "prepared_by")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

    def save_model(self, request, obj, form, change):
        """Auto-fill prepared_by with logged-in user's full name"""
        if not change:  # Only on creation
            # Get first name and last name
            first_name = request.user.first_name
            last_name = request.user.last_name
            
            # If both names exist, use "FirstName LastName"
            if first_name and last_name:
                obj.prepared_by = f"{first_name} {last_name}"
            # If only first name exists
            elif first_name:
                obj.prepared_by = first_name
            # If only last name exists
            elif last_name:
                obj.prepared_by = last_name
            # Fallback to username if no names are set
            else:
                obj.prepared_by = request.user.username
        super().save_model(request, obj, form, change)

    inlines = [ServiceRepairImageInline, ServiceRepairFileInline]

    class Media:
        js = ("inventory/js/service_repair_inline.js",)
        css = {
            "all": ("inventory/css/service_repair_inline.css",)
        }
    
    actions = ["export_service_repairs_to_csv"]

    @admin.action(description="📤 Export selected service repairs to CSV")
    def export_service_repairs_to_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="service_repairs.csv"'
        writer = csv.writer(response)

        writer.writerow([
            "Unit Model", "Serial Number", "Head No.", "Company", "Issue/Problem",
            "Parts Replaced", "Action Taken", "Received Date", "Date Release", 
            "Status", "Prepared By"
        ])

        for repair in queryset:
            writer.writerow([
                repair.unit_model,
                repair.serial_number,
                repair.head_no or "",
                repair.company or "",
                repair.issue_problem,
                repair.parts_replaced or "",
                repair.action_taken or "",
                repair.received_date.strftime("%m-%d-%Y") if repair.received_date else "",
                repair.date_release.strftime("%m-%d-%Y") if repair.date_release else "",
                repair.status,
                repair.prepared_by or "",
            ])

        return response

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = ["prepared_by", "created_at", "updated_at"]
        if obj:
            readonly_fields.append("received_date")
        return readonly_fields


# ------------------------------
# ADMIN: Item with Export + Popup Notifications
# ------------------------------
@admin.register(Item)
class ItemAdmin(MaintenanceAdminMixin, admin.ModelAdmin):
    list_display = (
        "serial_number",
        "model_name",
        "category",
        "company",
        "purchase_date",
        "display_warranty_expiry",
        "display_borrow_date",
        "display_return_date",
        "colored_status",
        "prepared_by",
    )
    list_filter = ("category", "status", "company")
    search_fields = ("serial_number", "model_name", "company", "prepared_by")
    readonly_fields = ("warranty_expiry", "prepared_by")

    fieldsets = (
        ("Basic Information", {
            "fields": ("serial_number", "model_name", "category", "company", "prepared_by")
        }),
        ("Warranty Details", {
            "fields": ("purchase_date", "warranty_months", "warranty_expiry", "status")
        }),
        ("Technical Details", {
            "fields": ("print_head_no", "part_no", "date_tested", "date_delivered", "dual_sided")
        }),
        ("Remarks", {
            "fields": ("remarks",)
        }),
    )

    actions = ["export_items_to_csv", "export_items_to_pdf", "mark_selected_as_returned"]

    def save_model(self, request, obj, form, change):
        """Auto-fill prepared_by with logged-in user's full name"""
        if not change:  # Only on creation
            # Get first name and last name
            first_name = request.user.first_name
            last_name = request.user.last_name
            
            # If both names exist, use "FirstName LastName"
            if first_name and last_name:
                obj.prepared_by = f"{first_name} {last_name}"
            # If only first name exists
            elif first_name:
                obj.prepared_by = first_name
            # If only last name exists
            elif last_name:
                obj.prepared_by = last_name
            # Fallback to username if no names are set
            else:
                obj.prepared_by = request.user.username
        super().save_model(request, obj, form, change)

    def colored_status(self, obj):
        if obj.status == "Warranty":
            return format_html('<span style="color: green; font-weight: bold;">Warranty</span>')
        elif obj.status == "Expired":
            return format_html('<span style="color: red; font-weight: bold;">Expired</span>')
        elif obj.status == "Borrow":
            return format_html('<span style="color: orange; font-weight: bold;">Borrowed</span>')
        elif obj.status == "Returned":
            return format_html('<span style="color: yellow; font-weight: bold;">Returned</span>')
        return obj.status

    colored_status.short_description = "Status"

    def mark_selected_as_returned(self, request, queryset):
        updated = 0
        for item in queryset:
            if item.status == "Borrow":
                item.mark_as_returned()
                updated += 1
        self.message_user(request, f"{updated} item(s) marked as Returned.")
    mark_selected_as_returned.short_description = "🔄 Service Unit Returned"

    def display_borrow_date(self, obj):
        return obj.borrow_date.strftime("%m-%d-%Y") if obj.borrow_date else "—"
    display_borrow_date.short_description = "Borrow Date"

    def display_return_date(self, obj):
        return obj.return_date.strftime("%m-%d-%Y") if obj.return_date else "—"
    display_return_date.short_description = "Return Date"

    @admin.action(description="📤 Export selected items to CSV")
    def export_items_to_csv(self, request, queryset):
        if not request.user.is_superuser:
            self.message_user(request, "You do not have permission to export inventory data.", level="error")
            return

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="inventory_export.csv"'
        writer = csv.writer(response)

        writer.writerow([
            "Serial Number", "Model Name", "Category", "Company",
            "Purchase Date", "Warranty Expiry", "Status",
            "Prepared By", "Remarks"
        ])

        for item in queryset:
            expiry = (
                item.warranty_expiry.strftime("%m-%d-%Y")
                if item.warranty_expiry and not (item.status and item.status.lower() == "borrow")
                else "—"
            )
            writer.writerow([
                item.serial_number,
                item.model_name,
                item.category,
                item.company,
                item.purchase_date.strftime("%m-%d-%Y") if item.purchase_date else "",
                expiry,
                item.status,
                item.prepared_by or "",
                item.remarks or "",
            ])

        return response

    @admin.action(description="📄 Export selected items to PDF")
    def export_items_to_pdf(self, request, queryset):
        if not request.user.is_superuser:
            self.message_user(request, "You do not have permission to export to PDF.", level="error")
            return

        buffer = BytesIO()

        def add_footer(canvas, doc):
            canvas.saveState()
            footer_text = f"Generated by: {request.user.username} — {timezone.now().strftime('%m-%d-%Y %H:%M')}"
            page_number = f"Page {doc.page}"
            canvas.setFont("Helvetica", 9)
            canvas.drawString(40, 20, footer_text)
            canvas.drawRightString(landscape(A4)[0] - 40, 20, page_number)
            canvas.restoreState()

        pdf = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=10,
            bottomMargin=40,
        )

        elements = []
        styles = getSampleStyleSheet()
        normal_style = styles["Normal"]

        header_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'arb_header.png')
        try:
            elements.append(Image(header_path, width=500, height=90))
            elements.append(Spacer(1, 20))
        except Exception:
            elements.append(Paragraph("<b>ARB Logography Business Solutions Inc.</b>", styles["Title"]))
            elements.append(Spacer(1, 10))

        elements.append(Paragraph("<b>Inventory Report</b>", styles["Title"]))
        elements.append(Spacer(1, 15))

        data = [[
            "Serial Number", "Model Name", "Category", "Company",
            "Purchase Date", "Warranty Expiry", "Status", "Prepared By", "Remarks"
        ]]

        for item in queryset:
            expiry = (
                item.warranty_expiry.strftime("%m-%d-%Y")
                if item.warranty_expiry and not (item.status and item.status.lower() == "borrow")
                else "—"
            )
            data.append([
                Paragraph(item.serial_number or "", normal_style),
                Paragraph(item.model_name or "", normal_style),
                Paragraph(item.category or "", normal_style),
                Paragraph(item.company or "", normal_style),
                Paragraph(item.purchase_date.strftime("%m-%d-%Y") if item.purchase_date else "", normal_style),
                Paragraph(expiry, normal_style),
                Paragraph(item.status or "", normal_style),
                Paragraph(item.prepared_by or "", normal_style),
                Paragraph(item.remarks or "", normal_style),
            ])

        table = Table(data, repeatRows=1, colWidths=[70, 100, 70, 90, 75, 80, 70, 80, 180])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#003366")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))

        elements.append(table)
        pdf.build(elements, onFirstPage=add_footer, onLaterPages=add_footer)

        buffer.seek(0)
        response = HttpResponse(buffer, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="inventory_export_landscape.pdf"'
        return response

    def get_actions(self, request):
        actions = super().get_actions(request)
        if not request.user.is_superuser:
            actions.pop("export_items_to_csv", None)
            actions.pop("export_items_to_pdf", None)
        return actions

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = ["warranty_expiry", "prepared_by"]
        return readonly_fields

    def display_warranty_expiry(self, obj):
        if obj.status and obj.status.lower() == "borrow":
            return "—"
        return obj.warranty_expiry.strftime("%m-%d-%Y") if obj.warranty_expiry else ""
    display_warranty_expiry.short_description = "Warranty Expiry"

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        can_see_popup = (
            request.user.is_superuser
            or request.user.has_perm("inventory.can_view_expiry_popup")
        )

        if can_see_popup:
            today = timezone.now().date()
            last_popup_date = request.session.get("last_expiry_popup_date")

            if str(today) != last_popup_date:
                three_months_from_now = today + timedelta(days=90)
                expiring_items = Item.objects.filter(
                    warranty_expiry__range=(today, three_months_from_now)
                ).exclude(status__iexact="borrow")

                if expiring_items.exists():
                    extra_context["expiring_items"] = expiring_items
                    request.session["last_expiry_popup_date"] = str(today)

        return super().changelist_view(request, extra_context=extra_context)

    class Media:
        js = (
            "inventory/js/warranty_autofill.js",
            "inventory/js/expiry_popup.js",
            "inventory/js/force_logout_popup.js",
            "inventory/js/admin_file_preview.js",
        )
        css = {
            "all": (
                "inventory/css/expiry_popup.css",
                "inventory/css/force_logout_popup.css",
                "inventory/css/admin_file_preview.css",
            )
        }


# ------------------------------
# INLINE: User Log Entries
# ------------------------------
class UserLogEntryInline(MaintenanceAdminMixin,admin.TabularInline):
    model = LogEntry
    fields = ("action_time", "content_type", "object_repr", "action_flag", "formatted_change_message")
    readonly_fields = fields
    extra = 0
    can_delete = False
    verbose_name_plural = "Recent Admin Actions"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("content_type").order_by("-action_time")

    def has_add_permission(self, request, obj=None): return False
    def has_change_permission(self, request, obj=None): return False

    def formatted_change_message(self, obj):
        msg = obj.get_change_message()
        if msg == "[{'added': {}}]":
            return "added"
        elif msg == "[{'changed': {}}]":
            return "changed"
        elif msg == "[{'deleted': {}}]":
            return "deleted"
        return msg
    formatted_change_message.short_description = "Change Message"


# ------------------------------
# ADMIN: User with inline logs
# ------------------------------
class UserAdmin(MaintenanceAdminMixin,BaseUserAdmin):
    inlines = [UserLogEntryInline]
    list_display = ("username", "email", "is_staff", "is_active", "last_login", "date_joined")


# ------------------------------
# ADMIN: LogEntry (Superuser only)
# ------------------------------
@admin.register(LogEntry)
class LogEntryAdmin(MaintenanceAdminMixin,admin.ModelAdmin):
    list_display = ("user", "content_type", "object_repr", "action_flag", "change_message", "action_time")
    list_filter = ("user", "content_type", "action_flag")
    search_fields = ("user__username", "object_repr", "change_message")
    date_hierarchy = "action_time"
    actions = ["export_selected_logs"]

    @admin.action(description="Export selected logs to CSV")
    def export_selected_logs(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="admin_logs.csv"'
        writer = csv.writer(response)
        writer.writerow(["User", "Action", "Object", "Message", "Date/Time"])

        for log in queryset:
            writer.writerow([
                log.user.username if log.user else "System",
                log.get_action_flag_display(),
                log.object_repr,
                log.get_change_message(),
                log.action_time.strftime("%m-%d-%Y %H:%M:%S"),
            ])
        return response

    def has_module_permission(self, request): return request.user.is_superuser
    def has_view_permission(self, request, obj=None): return request.user.is_superuser
    def has_change_permission(self, request, obj=None): return request.user.is_superuser
    def has_delete_permission(self, request, obj=None): return request.user.is_superuser
    def has_add_permission(self, request): return False


# ------------------------------
# REGISTER USER ADMIN
# ------------------------------
admin.site.unregister(User)
admin.site.register(User, UserAdmin)