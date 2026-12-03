from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.admin.models import LogEntry
from django.db import models
from django.http import HttpResponse
from django.utils.html import format_html
from django.utils import timezone
from django.conf import settings
from datetime import date, timedelta
from reportlab.lib.pagesizes import letter, A4, landscape
from io import BytesIO
import csv
import os
import qrcode
import json

# Export - Stocks
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT, TA_JUSTIFY
import io


from .models import Item, ServiceRepair, RMA, TradeIn


# Import/Export ← THESE LINES ARE CRITICAL
from import_export.admin import ImportExportModelAdmin
from .resources import ItemResource

# PDF tools
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
)
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from .models import ServiceRepair, ServiceRepairImage, ServiceRepairFile
from .models import TradeIn, TradeInImage, TradeInFile, Item
from .models import RMA, RMAImage, RMAFile  # ✅ Import RMA models
from .mixins import MaintenanceAdminMixin
from .forms import ItemForm, ServiceRepairForm, RMAForm, TradeInForm

# Stocks 
from django.urls import reverse
from django.db.models import F, Sum, Q
from .models import Stock, StockMovement

from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ------------------------------
# ⚙️ CONFIGURATION (from settings)
# ------------------------------
DEFAULT_VISIBLE_TO = "staff_and_superuser"
VISIBLE_TO = getattr(settings, "WARRANTY_POPUP_VISIBLE_TO", DEFAULT_VISIBLE_TO)

# ===================================================================
# ✅ QR CODE GENERATION ACTION
# ===================================================================
def generate_qr_code_pdf(modeladmin, request, queryset):
    """
    Admin action to generate QR codes for selected items in PDF format.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Settings
    qr_size = 2 * inch
    margin = 0.5 * inch
    codes_per_row = 3
    codes_per_column = 3
    x_spacing = (width - 2 * margin) / codes_per_row
    y_spacing = (height - 2 * margin) / codes_per_column
    
    x_positions = [margin + i * x_spacing for i in range(codes_per_row)]
    y_positions = [height - margin - (i + 1) * y_spacing for i in range(codes_per_column)]
    
    count = 0
    
    for item in queryset:
        # Prepare QR data
        qr_data = {
            'model': item.__class__.__name__,
            'serial_number': getattr(item, 'serial_number', ''),
        }
        
        # Add all relevant fields
        field_names = ['model_name', 'unit_model', 'company', 'category', 'status',
                      'warranty_months', 'dual_sided', 'scanner_type', 'part_no',
                      'print_head_no', 'rma_number', 'customer_name', 'trade_in_value']
        
        for field_name in field_names:
            if hasattr(item, field_name):
                value = getattr(item, field_name)
                if value is not None:
                    qr_data[field_name] = str(value)
        
        # Add date fields
        date_fields = ['purchase_date', 'warranty_expiry', 'date_tested', 
                      'date_delivered', 'received_date', 'date_received', 
                      'date_completed', 'date_processed']
        
        for field_name in date_fields:
            if hasattr(item, field_name):
                field_value = getattr(item, field_name)
                if field_value:
                    if isinstance(field_value, date):
                        qr_data[field_name] = field_value.strftime('%m-%d-%Y')
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        # Calculate position
        row = count % codes_per_row
        col = (count // codes_per_row) % codes_per_column
        
        # New page if needed
        if count > 0 and count % (codes_per_row * codes_per_column) == 0:
            pdf.showPage()
        
        x = x_positions[row]
        y = y_positions[col]
        
        # Draw QR code
        img_reader = ImageReader(img_buffer)
        pdf.drawImage(img_reader, x, y + 0.3 * inch, width=qr_size, height=qr_size) 
        
        # Draw serial number
        serial = getattr(item, 'serial_number', 'N/A')
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawCentredString(x + qr_size / 2, y + 0.1 * inch, serial)
        
        # Draw model info
        model_info = qr_data.get('model_name') or qr_data.get('unit_model', '')
        if model_info:
            pdf.setFont("Helvetica", 8)
            pdf.drawCentredString(x + qr_size / 2, y - 0.1 * inch, model_info)
        
        count += 1
    
    pdf.save()
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="qr_codes_{queryset.count()}_items.pdf"'
    return response

generate_qr_code_pdf.short_description = "📱 Generate QR Codes (PDF)"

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
    form = RMAForm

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
    
    # Export to CSV and Generate QR
    actions = [generate_qr_code_pdf,"export_rma_to_csv"]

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
                rma.received_date.strftime("%m-%d-%y") if rma.received_date else "",
                rma.date_release.strftime("%m-%d-%y") if rma.date_release else "",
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
    form = TradeInForm
    actions = [generate_qr_code_pdf]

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
    search_fields = ("model_name", "serial_number", "company", "head_no",)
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
    form = ServiceRepairForm

    list_display = (
        "unit_model",
        "serial_number",
        "company",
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
    
    actions = [generate_qr_code_pdf,"export_service_repairs_to_csv"]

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
                repair.received_date.strftime("%m-%d-%y") if repair.received_date else "",
                repair.date_release.strftime("%m-%d-%y") if repair.date_release else "",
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
class ItemAdmin(MaintenanceAdminMixin, ImportExportModelAdmin, admin.ModelAdmin):
    form = ItemForm  # ✅ ADD THIS LINE - Forces admin to use custom form
    resource_class = ItemResource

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
        "delivery_receipt_no",
    )
    list_filter = ("category", "status", "company")
    search_fields = ("serial_number", "model_name", "company", "prepared_by","delivery_receipt_no")
    readonly_fields = ("warranty_expiry", "prepared_by")

    fieldsets = (
        ("Basic Information", {
            "fields": ("serial_number", "model_name", "category", "company", "prepared_by")
        }),
        ("Warranty Details", {
            "fields": ("purchase_date", "warranty_months", "warranty_expiry", "status","delivery_receipt_no")
        }),
        ("Technical Details", {
            "fields": ("print_head_no", "part_no", "date_tested", "date_delivered", "dual_sided")
        }),
        ("Remarks", {
            "fields": ("remarks",)
        }),
    )

    actions = [generate_qr_code_pdf,"export_items_to_csv", "export_items_to_pdf", "mark_selected_as_returned","generate_certificate"]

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
        return obj.borrow_date.strftime("%m-%d-%y") if obj.borrow_date else "—"
    display_borrow_date.short_description = "Borrow Date"

    def display_return_date(self, obj):
        return obj.return_date.strftime("%m-%d-%y") if obj.return_date else "—"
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
                item.warranty_expiry.strftime("%m-%d-%y")
                if item.warranty_expiry and not (item.status and item.status.lower() == "borrow")
                else "—"
            )
            writer.writerow([
                item.serial_number,
                item.model_name,
                item.category,
                item.company,
                item.purchase_date.strftime("%m-%d-%y") if item.purchase_date else "",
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
            footer_text = f"Generated by: {request.user.username} — {timezone.now().strftime('%m-%d-%y %H:%M')}"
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
                item.warranty_expiry.strftime("%m-%d-%y")
                if item.warranty_expiry and not (item.status and item.status.lower() == "borrow")
                else "—"
            )
            data.append([
                Paragraph(item.serial_number or "", normal_style),
                Paragraph(item.model_name or "", normal_style),
                Paragraph(item.category or "", normal_style),
                Paragraph(item.company or "", normal_style),
                Paragraph(item.purchase_date.strftime("%m-%d-%y") if item.purchase_date else "", normal_style),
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
        return obj.warranty_expiry.strftime("%m-%d-%y") if obj.warranty_expiry else ""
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
    
    # ===================================================================
    # CERTIFICATE GENERATOR - UPDATED FOR YOUR EXACT LOGO PATHS
    # ===================================================================
    
    calibre_font = os.path.join(settings.BASE_DIR, "fonts", "Calibre-Regular.ttf")
    arial_font = os.path.join(settings.BASE_DIR, "fonts", "Arial.ttf")
    verdana_font = os.path.join(settings.BASE_DIR, "fonts", "Verdana.ttf")
    cg_regular = os.path.join(settings.BASE_DIR, "fonts", "century-gothic-regular.ttf")
    cg_bold = os.path.join(settings.BASE_DIR, "fonts", "century-gothic-bold.ttf")

    pdfmetrics.registerFont(TTFont("Calibre", calibre_font))
    pdfmetrics.registerFont(TTFont("Arial", arial_font))
    pdfmetrics.registerFont(TTFont("Verdana", verdana_font))
    pdfmetrics.registerFont(TTFont("CenturyGothic", cg_regular))
    pdfmetrics.registerFont(TTFont("CenturyGothic-Bold", cg_bold))

    def add_watermark(self, canvas, doc):
        canvas.saveState()
        
        # Watermark style
        canvas.setFont("Verdana", 90)
        canvas.setFillColor(Color(0.6, 0.6, 0.6, alpha=0.2))
        
        # Move to center of page
        canvas.translate(A4[0] / 2, A4[1] / 2)
        
        # Rotate diagonally
        canvas.rotate(45)
        
        # Draw watermark text
        canvas.drawCentredString(0, 0, "CONFIDENTIAL")
        
        canvas.restoreState()
        
    def generate_certificate(self, request, queryset):
        """Generate Warranty Certificate PDF - Multi-Item with Inline Serial Numbers"""
        
        item_count = queryset.count()
        
        if item_count == 0:
            self.message_user(request, '⚠️ Please select at least one item to generate certificate.', level='warning')
            return
        
        # Create PDF response
        if item_count == 1:
            filename = f'Warranty_Certificate_{queryset.first().serial_number}_{datetime.now().strftime("%Y%m%d")}.pdf'
        else:
            filename = f'Warranty_Certificate_Multiple_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        buffer = io.BytesIO()
        
        # ===================================================================
        # CUSTOM PAGE TEMPLATE WITH AUTO PAGE NUMBERS
        # ===================================================================
        
        def add_page_number(canvas, doc):
            canvas.saveState()

            # DRAW LOGO
            logo_path = os.path.join(settings.BASE_DIR, "static", "images", "arb_header.png")
            if os.path.exists(logo_path):
                canvas.drawImage(
                    logo_path,
                    0.75*inch,
                    A4[1] - 1.6*inch,
                    width=6.9*inch,
                    height=1.5*inch,
                    preserveAspectRatio=True,
                    mask='auto'
                )

            # Footer line
        class NumberedCanvas(canvas.Canvas):
            def __init__(self, *args, **kwargs):
                canvas.Canvas.__init__(self, *args, **kwargs)
                self._saved_page_states = []

            def showPage(self):
                self._saved_page_states.append(dict(self.__dict__))
                self._startPage()

            def save(self):
                """Add watermark and page info to each page (Page X of Y)"""
                num_pages = len(self._saved_page_states)

                for state in self._saved_page_states:
                    self.__dict__.update(state)

                    # --- Draw watermark first so it's behind content ---
                    self.draw_watermark()

                    # --- Draw page number / footer ---
                    self.draw_page_number(num_pages)

                    canvas.Canvas.showPage(self)

                canvas.Canvas.save(self)

            def draw_watermark(self):
                self.saveState()
                self.setFont("CenturyGothic", 90)  
                self.setFillColor(Color(0.6, 0.6, 0.6, alpha=0.15))  
                self.translate(A4[0]/2, A4[1]/2)
                self.rotate(45)
                self.drawCentredString(0, 0, "CONFIDENTIAL")
                self.restoreState()

            def draw_page_number(self, page_count):
                page_num = self._pageNumber

                self.setFont("CenturyGothic", 8)

                # First text (purple)
                self.setFillColor(colors.HexColor("#7030A0"))
                self.drawRightString(
                    7.75*inch,
                    0.55*inch,
                    "ARB_Warranty Certificate_rev.01"
                )

                # Second text (orange)
                self.setFillColor(colors.HexColor("#ED7D31"))
                self.drawRightString(
                    7.75*inch,
                    0.40*inch,
                    f"Page {page_num} of {page_count}"
                )
        
        # Create document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1.6*inch,
            bottomMargin=0.75*inch,
            onPage=add_page_number,
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # ===================================================================
        # CUSTOM STYLES
        # ===================================================================
        
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=12,
            textColor=colors.black,
            alignment=TA_CENTER,
            spaceAfter=10,
            fontName='CenturyGothic-Bold'
        )
        
        section_header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            alignment=TA_LEFT,
            spaceAfter=10,
            spaceBefore=10,
            fontName='CenturyGothic-Bold'
        )
        
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            alignment=TA_JUSTIFY,
            spaceAfter=10,
            leading=14,
        )
        
        # ===================================================================
        # LOGO
        # ===================================================================
        
        logo_paths = [
            r'C:\Users\ARB_Christian\Desktop\warranty_checker\static\images\arb_header.png',
            r'C:\Users\ARB_Christian\Desktop\warranty_checker\staticfiles\images\arb_header.png',
        ]
        
        try:
            base_dir = settings.BASE_DIR
            logo_paths.extend([
                os.path.join(base_dir, 'static', 'images', 'arb_header.png'),
                os.path.join(base_dir, 'staticfiles', 'images', 'arb_header.png'),
            ])
        except:
            pass
        
        logo_found = False
        for path in logo_paths:
            if os.path.exists(path):
                try:
                    logo = Image(path, width=6.5*inch, height=1.2*inch)
                    elements.append(Spacer(1, 0.2*inch))
                    logo_found = True
                    break
                except:
                    pass
        
        if not logo_found:
            company_header = Paragraph("ARB LOGOGRAPHY BUSINESS SOLUTIONS INC.", title_style)
            website = Paragraph('<para align=right textColor="blue">www.arblogography.com</para>', body_style)
            elements.append(company_header)
            elements.append(website)
        
        # ===================================================================
        # TITLE
        # ===================================================================
        
        elements.append(Paragraph("WARRANTY CERTIFICATE", title_style))
        
        # ===================================================================
        # WARRANTY INFORMATION - INLINE SERIAL NUMBERS
        # ===================================================================
        
        elements.append(Paragraph("<u><b>Warranty Information</b></u>", section_header_style))
        elements.append(Spacer(1, 0.1*inch))
        
        # ===================================================================
        # COLLECT DATA FROM ALL ITEMS
        # ===================================================================
        
        # Get first item for printer model and company
        first_item = queryset.first()
        model_name = first_item.model_name or '[BRAND, UNIT MODEL]'
        company = first_item.company or '[CLIENT NAME]'
        
        # Collect all serial numbers - comma-separated, no spaces
        serial_numbers = ','.join([item.serial_number for item in queryset if item.serial_number])
        if not serial_numbers:
            serial_numbers = '[SERIAL NUMBERS]'
        
        # Collect DR numbers - comma-separated, no spaces
        dr_numbers_list = [getattr(item, 'delivery_receipt_no', '') for item in queryset if getattr(item, 'delivery_receipt_no', '')]
        if dr_numbers_list:
            dr_numbers = ','.join(dr_numbers_list)
        else:
            dr_numbers = '[DR NUMBER]'
        
        # ===================================================================
        # WARRANTY PARAGRAPH WITH INLINE SERIAL NUMBERS
        # ===================================================================
        
        warranty_text = f"""
        The <b>{model_name}</b>, delivered to <b>{company}</b>, with Serial No. 
        <b>{serial_numbers}</b> and Delivery Receipt No. <b>{dr_numbers}</b>, is covered by a 
        <b><u>Limited Two (2) Year Warranty</u></b> provided by ARB Logography Business Solutions Inc.
        """
        
        elements.append(Paragraph(warranty_text, body_style))
        
        # ===================================================================
        # REST OF CERTIFICATE (SAME FOR ALL)
        # ===================================================================
        
        warranty_start_text = f"""
        The warranty period shall commence on <b>{datetime.now().strftime('%B %d, %Y')}</b>.
        """
        elements.append(Paragraph(warranty_start_text, body_style))
        
        support_hours = """
        Free technical support shall be provided during the warranty period. Technical support 
        engineers are available to diagnose and troubleshoot issues from 9:00 AM to 6:00 PM, 
        Monday to Friday, excluding holidays.
        """
        elements.append(Paragraph(support_hours, body_style))
        
        contact_text = """
        For technical assistance, you may contact ARB Logography Technical Support at:<br/>
        <b>Telephone:</b> +63 02 8252 5371<br/>
        <b>Mobile:</b> +63 917 521 0517<br/>
        <b>Email Address:</b> <u><b><font color="#0563C1">technical@arblogography.com</font></b></u>
        """
        elements.append(Paragraph(contact_text, body_style))
        
        onsite_text = """
        If the issue cannot be resolved remotely, a technical support engineer will schedule 
        an on-site visit to conduct diagnostic checks or troubleshooting. Transportation, meal, 
        and lodging expenses will be free of charge for locations within Metro Manila. 
        For locations outside Metro Manila, the hardware device must be returned to our head 
        office via courier for inspection, diagnostic evaluation, and repair. All shipping 
        and courier costs shall be borne by the client.
        """
        elements.append(Paragraph(onsite_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # ===================================================================
        # TERMS OF WARRANTY
        # ===================================================================
        
        elements.append(Paragraph("<u><b>Terms of the Warranty</b></u>", section_header_style))
        elements.append(Spacer(1, 0.1*inch))
        
        terms1 = """
        ARB Logography warrants that the hardware product purchased is free from defects 
        in materials and workmanship under normal use during the warranty period.
        """
        elements.append(Paragraph(terms1, body_style))
        
        terms2 = """
        This warranty applies only to the original purchaser and is non-transferable. 
        Expendable or consumable parts are not covered by this warranty.
        """
        elements.append(Paragraph(terms2, body_style))
        
        terms3 = """
        During the warranty period, ARB Logography, at its discretion, will repair or 
        replace defective parts at no additional cost. Replacement parts may be new or 
        serviceable used parts that are equivalent to or superior in performance to new parts.
        """
        elements.append(Paragraph(terms3, body_style))
        
        terms4 = """
        All defective parts replaced under this warranty shall become the property of 
        ARB Logography.
        """
        elements.append(Paragraph(terms4, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # ===================================================================
        # WARRANTY LIMITATIONS
        # ===================================================================
        
        elements.append(Paragraph("<u><b>Warranty Limitations</b></u>", section_header_style))
        elements.append(Spacer(1, 0.1*inch))
        
        limitations_intro = """
        This limited warranty shall be considered null and void under the following circumstances:
        """
        elements.append(Paragraph(limitations_intro, body_style))
        
        limitations_text = """
        • Modification or repair of any covered product or part by the end user or any 
        unauthorized third party.<br/>
        • Improper use, improper installation, lack of regular maintenance or cleaning, or 
        damage caused by accident or negligence.<br/>
        • Failure to protect the product from electrostatic discharge, extreme temperature 
        or humidity, or physical abuse.<br/>
        • Damage caused by the use of parts or accessories not supplied or sold by 
        ARB Logography.<br/>
        • Damage resulting from acts of God (e.g., natural disasters).
        """
        elements.append(Paragraph(limitations_text, body_style))
        elements.append(Spacer(1, 0.3*inch))
        
        # ===================================================================
        # CONFORME SECTION
        # ===================================================================
        
        elements.append(Paragraph("<b>CONFORME:</b>", body_style))
        elements.append(Spacer(1, 0.5*inch))
        
        signature_data = [
            ['_' * 40],
            ['Signature Over Printed Name'],
            [''],
            ['_' * 40],
            ['Date Signed']
        ]
        
        signature_table = Table(signature_data, colWidths=[6.5*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, 1), 2),
            ('TOPPADDING', (0, 2), (-1, 2), 10),
        ]))
        
        elements.append(signature_table)
        
        # Footer with auto page numbers is added by add_page_number()
        
        # ===================================================================
        # BUILD PDF
        # ===================================================================
        
        doc.build(
            elements,
            onFirstPage=add_page_number, 
            onLaterPages=add_page_number,
            canvasmaker=NumberedCanvas,
        )
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        # Success message
        if item_count == 1:
            self.message_user(request, f'✅ Certificate generated for {first_item.serial_number}')
        else:
            self.message_user(request, f'✅ Certificate generated for {item_count} items')
        
        return response

    generate_certificate.short_description = '📄 Generate Certificate'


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
                log.action_time.strftime("%m-%d-%y %H:%M:%S"),
            ])
        return response

    def has_module_permission(self, request): return request.user.is_superuser
    def has_view_permission(self, request, obj=None): return request.user.is_superuser
    def has_change_permission(self, request, obj=None): return request.user.is_superuser
    def has_delete_permission(self, request, obj=None): return request.user.is_superuser
    def has_add_permission(self, request): return False



# ------------------------------
# STOCKS 
# ------------------------------

class StockMovementInline(admin.TabularInline):
    """Show stock movements inline with stock item"""
    model = StockMovement
    extra = 1
    fields = ('movement_type', 'quantity', 'date', 'reference', 'remarks', 'performed_by')
    readonly_fields = ('performed_by',)
    ordering = ['-date']

    def get_formset(self, request, obj=None, **kwargs):
        """Auto-fill performed_by in inline forms"""
        formset = super().get_formset(request, obj, **kwargs)
        
        # Store request in formset so we can access it in save
        formset.request = request
        
        return formset


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = (
        'sku',
        'item_name',
        'category',
        'supplier',
        'stock_status_badge',
        'current_stock_display',
        'acquisition_price',
        'total_value_display',
        'last_in_display',
        'last_out_display',
    )
    
    list_filter = (
        'stock_status',
        'category',
        'supplier',
        'last_in_date',
        'last_out_date',
    )
    
    search_fields = (
        'item_name',
        'sku',
        'supplier',
        'remarks',
    )
    
    readonly_fields = (
        'created_at',
        'updated_at',
        'total_value_display',
        'stock_history',
    )
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'item_name',
                'sku',
                'category',
                'supplier',
            )
        }),
        ('Pricing', {
            'fields': (
                'acquisition_price',
                'total_value_display',
            )
        }),
        ('Stock Information', {
            'fields': (
                'current_stock',
                'minimum_stock',
                'stock_status',
                'location',
            )
        }),
        ('Last Stock In (Receipt)', {
            'fields': (
                'last_in_qty',
                'last_in_date',
            ),
            'classes': ('collapse',),
        }),
        ('Last Stock Out (Release)', {
            'fields': (
                'last_out_qty',
                'last_out_date',
            ),
            'classes': ('collapse',),
        }),
        ('Additional Information', {
            'fields': (
                'remarks',
                'stock_history',
            ),
            'classes': ('collapse',),
        }),
        ('System Information', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )
    
    inlines = [StockMovementInline]
    
    actions = [
        'mark_low_stock',
        'mark_in_stock',
        'mark_out_of_stock',
        'export_stock_to_pdf',
        'export_low_stock_pdf',
        'export_inventory_valuation_pdf',
    ]

    def save_formset(self, request, form, formset, change):
        """Auto-populate performed_by for inline stock movements"""
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, StockMovement) and not instance.pk:
                # New movement, auto-fill performed_by
                instance.performed_by = request.user.get_full_name() or request.user.username
            instance.save()
        formset.save_m2m()
    
    def stock_status_badge(self, obj):
        """Display stock status with color coding"""
        colors = {
            'In Stock': '#28a745',
            'Low Stock': '#ffc107',
            'Out of Stock': '#dc3545',
            'On Order': '#17a2b8',
            'Discontinued': '#6c757d',
        }
        color = colors.get(obj.stock_status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.stock_status
        )
    stock_status_badge.short_description = 'Status'
    
    def current_stock_display(self, obj):
        """Display current stock with warning if low"""
        if obj.is_low_stock():
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;">⚠️ {} units</span>',
                obj.current_stock
            )
        return f"{obj.current_stock} units"
    current_stock_display.short_description = 'Current Stock'
    
    def total_value_display(self, obj):
        """Display total value of stock"""
        if not obj.pk or obj.acquisition_price is None:
            return '-'
        total = obj.total_value()
        formatted_total = f'{total:,.2f}' 
        return format_html(
            '<strong style="color: #28a745;">₱{}</strong>', 
            formatted_total
        )
    total_value_display.short_description = 'Total Value'
    
    def last_in_display(self, obj):
        """Display last stock in information"""
        if obj.last_in_qty and obj.last_in_date:
            return f"{obj.last_in_qty} units ({obj.last_in_date.strftime('%m-%d-%Y')})"
        return '-'
    last_in_display.short_description = 'Last In'
    
    def last_out_display(self, obj):
        """Display last stock out information"""
        if obj.last_out_qty and obj.last_out_date:
            return f"{obj.last_out_qty} units ({obj.last_out_date.strftime('%m-%d-%Y')})"
        return '-'
    last_out_display.short_description = 'Last Out'
    
    def stock_history(self, obj):
        """Display stock movement history"""
        if not obj.pk:
            return "Save the item first to view history."
        
        movements = obj.movements.all()[:10]
        if not movements:
            return "No movement history yet."
        
        html = '<table style="width:100%; border-collapse: collapse;">'
        html += '<tr style="background: #f5f5f5;"><th style="padding:8px; text-align:left;">Date</th><th style="padding:8px; text-align:left;">Type</th><th style="padding:8px; text-align:left;">Qty</th><th style="padding:8px; text-align:left;">Reference</th></tr>'
        
        for movement in movements:
            color = '#28a745' if movement.movement_type == 'IN' else '#dc3545'
            sign = '+' if movement.movement_type == 'IN' else '-'
            html += f'<tr><td style="padding:8px;">{movement.date.strftime("%m-%d-%Y")}</td>'
            html += f'<td style="padding:8px;">{movement.get_movement_type_display()}</td>'
            html += f'<td style="padding:8px; color:{color}; font-weight:bold;">{sign}{movement.quantity}</td>'
            html += f'<td style="padding:8px;">{movement.reference or "-"}</td></tr>'
        
        html += '</table>'
        html += '<br><a href="{}">View All Movements</a>'.format(
            reverse('admin:inventory_stockmovement_changelist') + f'?stock_item__id__exact={obj.pk}'
        )
        
        return format_html(html)
    stock_history.short_description = 'Recent Movement History'
    
    # Actions
    def mark_low_stock(self, request, queryset):
        updated = queryset.update(stock_status='Low Stock')
        self.message_user(request, f'{updated} items marked as Low Stock.')
    mark_low_stock.short_description = 'Mark as Low Stock'
    
    def mark_in_stock(self, request, queryset):
        updated = queryset.update(stock_status='In Stock')
        self.message_user(request, f'{updated} items marked as In Stock.')
    mark_in_stock.short_description = 'Mark as In Stock'
    
    def mark_out_of_stock(self, request, queryset):
        updated = queryset.update(stock_status='Out of Stock')
        self.message_user(request, f'{updated} items marked as Out of Stock.')
    mark_out_of_stock.short_description = 'Mark as Out of Stock'
    
    def changelist_view(self, request, extra_context=None):
        """Add summary statistics to changelist"""
        extra_context = extra_context or {}
        
        # Calculate statistics
        total_items = Stock.objects.count()
        low_stock_items = Stock.objects.filter(
            Q(stock_status='Low Stock') | Q(current_stock__lte=models.F('minimum_stock'))
        ).count()
        out_of_stock_items = Stock.objects.filter(stock_status='Out of Stock').count()
        total_value = Stock.objects.aggregate(
            total=Sum(models.F('current_stock') * models.F('acquisition_price'))
        )['total'] or 0
        
        extra_context['total_items'] = total_items
        extra_context['low_stock_items'] = low_stock_items
        extra_context['out_of_stock_items'] = out_of_stock_items
        extra_context['total_stock_value'] = total_value
        
        return super().changelist_view(request, extra_context)
    
    def export_stock_to_pdf(self, request, queryset):
        """Export selected stock items to PDF with professional header"""
        
        # Create the HttpResponse object with PDF headers
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="stock_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
        
        # Create the PDF object using ReportLab
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),  # Landscape for more columns
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30,
        )
        
        # Container for PDF elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=TA_CENTER,
        )
        
        summary_style = ParagraphStyle(
            'Summary',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=10,
        )
        
        # ===================================================================
        # HEADER SECTION
        # ===================================================================
        
        # Company/System Title
        title = Paragraph("INVENTORY MANAGEMENT SYSTEM", title_style)
        elements.append(title)
        
        # Report Title
        report_title = Paragraph("Stock Inventory Report", subtitle_style)
        elements.append(report_title)
        
        # Report Info
        report_info = f"""
        <para align=center>
        Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
        Total Items in Report: {queryset.count()}<br/>
        </para>
        """
        elements.append(Paragraph(report_info, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # ===================================================================
        # SUMMARY STATISTICS
        # ===================================================================
        
        from django.db.models import Sum, F, Count, Q
        
        total_stock_value = queryset.exclude(
            acquisition_price__isnull=True
        ).aggregate(
            total=Sum(F('current_stock') * F('acquisition_price'))
        )['total'] or 0
        
        low_stock_count = queryset.filter(
            Q(stock_status='Low Stock') | Q(current_stock__lte=F('minimum_stock'))
        ).count()
        
        out_of_stock_count = queryset.filter(stock_status='Out of Stock').count()
        
        # Summary box
        summary_data = [
            ['SUMMARY STATISTICS', '', '', ''],
            ['Total Items:', str(queryset.count()), 'Total Value:', f'₱{total_stock_value:,.2f}'],
            ['Low Stock Items:', str(low_stock_count), 'Out of Stock:', str(out_of_stock_count)],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # ===================================================================
        # STOCK DATA TABLE
        # ===================================================================
        
        # Table headers
        data = [
            ['SKU', 'Item Name', 'Supplier', 'Category', 'Stock', 'Min', 'Unit Price', 'Total Value', 'Status']
        ]
        
        # Add data rows
        for stock in queryset.order_by('category', 'item_name'):
            # Truncate long names
            item_name = stock.item_name[:30] + '...' if len(stock.item_name) > 30 else stock.item_name
            supplier = stock.supplier[:15] + '...' if len(stock.supplier) > 15 else stock.supplier
            
            data.append([
                stock.sku,
                item_name,
                supplier,
                stock.category[:15],
                str(stock.current_stock),
                str(stock.minimum_stock),
                f'₱{stock.acquisition_price:,.2f}' if stock.acquisition_price else 'N/A',
                f'₱{stock.total_value():,.2f}',
                stock.stock_status
            ])
        
        # Create table
        table = Table(data, colWidths=[
            0.9*inch,  # SKU
            2.2*inch,  # Item Name
            1.3*inch,  # Supplier
            1.1*inch,  # Category
            0.6*inch,  # Stock
            0.5*inch,  # Min
            0.9*inch,  # Unit Price
            1.0*inch,  # Total Value
            0.9*inch,  # Status
        ])
        
        # Table styling
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),  # SKU
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),  # Item Name
            ('ALIGN', (2, 1), (2, -1), 'LEFT'),  # Supplier
            ('ALIGN', (3, 1), (3, -1), 'LEFT'),  # Category
            ('ALIGN', (4, 1), (5, -1), 'CENTER'),  # Stock, Min
            ('ALIGN', (6, 1), (7, -1), 'RIGHT'),  # Prices
            ('ALIGN', (8, 1), (8, -1), 'CENTER'),  # Status
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
            
            # Padding
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        elements.append(table)
        
        # ===================================================================
        # FOOTER
        # ===================================================================
        
        elements.append(Spacer(1, 0.3*inch))
        footer_text = f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        footer = Paragraph(f'<para align=center fontSize=8 textColor="#666666">{footer_text}</para>', styles['Normal'])
        elements.append(footer)
        
        # Build PDF
        doc.build(elements)
        
        # Get PDF from buffer
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, f'✅ PDF report generated with {queryset.count()} items.')
        return response

    export_stock_to_pdf.short_description = '📄 Export to PDF (with header)'


    def export_low_stock_pdf(self, request, queryset):
        """Export low stock items to PDF - Reorder Report"""
        
        # Filter for low stock only
        low_stock = Stock.objects.filter(
            Q(stock_status='Low Stock') | Q(current_stock__lte=F('minimum_stock'))
        )
        
        # Create PDF response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="low_stock_reorder_{datetime.now().strftime("%Y%m%d")}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Header
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=20, textColor=colors.HexColor('#d32f2f'), alignment=TA_CENTER, spaceAfter=12)
        
        title = Paragraph("⚠️ LOW STOCK REORDER REPORT", title_style)
        elements.append(title)
        
        subtitle = Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}<br/>Items Requiring Reorder: {low_stock.count()}", styles['Normal'])
        subtitle.alignment = TA_CENTER
        elements.append(subtitle)
        elements.append(Spacer(1, 0.3*inch))
        
        # Data table
        data = [['SKU', 'Item Name', 'Supplier', 'Current', 'Minimum', 'Need', 'Unit Price', 'Order Value']]
        
        for stock in low_stock.order_by('current_stock'):
            need = max(stock.minimum_stock - stock.current_stock + 5, 5)  # Order extra
            order_value = need * stock.acquisition_price if stock.acquisition_price else 0
            
            item_name = stock.item_name[:40] + '...' if len(stock.item_name) > 40 else stock.item_name
            
            data.append([
                stock.sku,
                item_name,
                stock.supplier[:20],
                str(stock.current_stock),
                str(stock.minimum_stock),
                str(need),
                f'₱{stock.acquisition_price:,.2f}' if stock.acquisition_price else 'N/A',
                f'₱{order_value:,.2f}'
            ])
        
        table = Table(data, colWidths=[0.8*inch, 2.5*inch, 1.2*inch, 0.6*inch, 0.6*inch, 0.6*inch, 0.9*inch, 1.0*inch])
        
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d32f2f')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (3, 1), (7, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ffebee')]),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ]))
        
        elements.append(table)
        
        # Footer
        elements.append(Spacer(1, 0.2*inch))
        footer = Paragraph(f'<para align=center fontSize=8>⚠️ Priority reorder recommended for items shown above</para>', styles['Normal'])
        elements.append(footer)
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, f'✅ Low stock PDF report generated with {low_stock.count()} items.')
        return response

    export_low_stock_pdf.short_description = '⚠️ Export Low Stock to PDF'


    def export_inventory_valuation_pdf(self, request, queryset):
        """Export inventory valuation report to PDF"""
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="inventory_valuation_{datetime.now().strftime("%Y%m%d")}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Header
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=22, textColor=colors.HexColor('#1f4788'), alignment=TA_CENTER, spaceAfter=12)
        
        title = Paragraph("INVENTORY VALUATION REPORT", title_style)
        elements.append(title)
        
        subtitle = Paragraph(f"As of {datetime.now().strftime('%B %d, %Y')}", styles['Normal'])
        subtitle.alignment = TA_CENTER
        elements.append(subtitle)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary statistics
        from django.db.models import Sum, F, Count
        
        total_items = Stock.objects.count()
        total_value = Stock.objects.exclude(acquisition_price__isnull=True).aggregate(
            total=Sum(F('current_stock') * F('acquisition_price'))
        )['total'] or 0
        
        summary_data = [
            ['Total Stock Items', str(total_items)],
            ['Total Inventory Value', f'₱{total_value:,.2f}'],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e3f2fd')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#1f4788')),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # By Category
        elements.append(Paragraph("Inventory Value by Category", styles['Heading2']))
        elements.append(Spacer(1, 0.1*inch))
        
        categories = Stock.objects.values('category').annotate(
            count=Count('id'),
            value=Sum(F('current_stock') * F('acquisition_price'))
        ).order_by('-value')
        
        cat_data = [['Category', 'Items', 'Total Value', 'Percentage']]
        
        for cat in categories:
            percentage = (cat['value'] / total_value * 100) if total_value > 0 and cat['value'] else 0
            cat_data.append([
                cat['category'],
                str(cat['count']),
                f"₱{cat['value']:,.2f}" if cat['value'] else '₱0.00',
                f"{percentage:.1f}%"
            ])
        
        cat_table = Table(cat_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1*inch])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(cat_table)
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, '✅ Inventory valuation PDF generated.')
        return response

    export_inventory_valuation_pdf.short_description = '💰 Export Valuation to PDF'


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        'date',
        'stock_item',
        'movement_type_display',
        'quantity_display',
        'reference',
        'performed_by',
    )
    
    list_filter = (
        'movement_type',
        'date',
        'stock_item__category',
    )
    
    search_fields = (
        'stock_item__item_name',
        'stock_item__sku',
        'reference',
        'remarks',
        'performed_by',
    )
    
    readonly_fields = ('created_at','performed_by',)
    
    fieldsets = (
        (None, {
            'fields': (
                'stock_item',
                'movement_type',
                'quantity',
                'date',
            )
        }),
        ('Transaction Details', {
            'fields': (
                'reference',
                'performed_by',
                'remarks',
            )
        }),
        ('System Information', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )
    
    date_hierarchy = 'date'

    actions = [
        'export_movements_to_pdf',
        'export_movements_by_type_pdf',
        'export_recent_movements_pdf',
    ]

    def save_model(self, request, obj, form, change):
        """Auto-fill performed_by with logged-in user"""
        if not change:
            obj.performed_by = request.user.get_full_name() or request.user.username
        super().save_model(request, obj, form, change)
    
    def export_movements_to_pdf(self, request, queryset):
        """Export selected stock movements to PDF with professional header"""
        
        # Create PDF response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="stock_movements_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30,
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=TA_CENTER,
        )
        
        # ===================================================================
        # HEADER SECTION
        # ===================================================================
        
        title = Paragraph("INVENTORY MANAGEMENT SYSTEM", title_style)
        elements.append(title)
        
        report_title = Paragraph("Stock Movement History Report", subtitle_style)
        elements.append(report_title)
        
        # Report Info
        report_info = f"""
        <para align=center>
        Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
        Total Transactions: {queryset.count()}<br/>
        </para>
        """
        elements.append(Paragraph(report_info, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # ===================================================================
        # SUMMARY STATISTICS
        # ===================================================================
        
        from django.db.models import Count, Sum, Q
        
        # Count by movement type
        stock_in = queryset.filter(movement_type='IN').count()
        stock_out = queryset.filter(movement_type='OUT').count()
        adjustments = queryset.filter(movement_type='ADJUST').count()
        returns = queryset.filter(movement_type='RETURN').count()
        
        # Total quantities
        total_in = queryset.filter(movement_type='IN').aggregate(Sum('quantity'))['quantity__sum'] or 0
        total_out = queryset.filter(movement_type='OUT').aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        # Summary box
        summary_data = [
            ['MOVEMENT SUMMARY', '', '', ''],
            ['Stock In Transactions:', str(stock_in), 'Total In Quantity:', str(total_in)],
            ['Stock Out Transactions:', str(stock_out), 'Total Out Quantity:', str(total_out)],
            ['Adjustments:', str(adjustments), 'Returns:', str(returns)],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 2*inch, 1.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # ===================================================================
        # MOVEMENT DATA TABLE
        # ===================================================================
        
        # Table headers
        data = [
            ['Date', 'Item Name', 'SKU', 'Type', 'Qty', 'Reference', 'Performed By', 'Remarks']
        ]
        
        # Add data rows
        for movement in queryset.order_by('-date', '-created_at'):
            # Truncate long text
            item_name = movement.stock_item.item_name[:25] + '...' if len(movement.stock_item.item_name) > 25 else movement.stock_item.item_name
            reference = movement.reference[:15] + '...' if movement.reference and len(movement.reference) > 15 else (movement.reference or '-')
            remarks = movement.remarks[:20] + '...' if movement.remarks and len(movement.remarks) > 20 else (movement.remarks or '-')
            performed_by = movement.performed_by[:15] + '...' if movement.performed_by and len(movement.performed_by) > 15 else (movement.performed_by or '-')
            
            # Color code quantity
            qty_display = f"+{movement.quantity}" if movement.movement_type == 'IN' else f"-{movement.quantity}"
            
            data.append([
                movement.date.strftime('%m-%d-%Y'),
                item_name,
                movement.stock_item.sku,
                movement.get_movement_type_display(),
                qty_display,
                reference,
                performed_by,
                remarks
            ])
        
        # Create table
        table = Table(data, colWidths=[
            0.9*inch,  # Date
            2.0*inch,  # Item Name
            0.9*inch,  # SKU
            1.0*inch,  # Type
            0.6*inch,  # Qty
            1.2*inch,  # Reference
            1.1*inch,  # Performed By
            1.5*inch,  # Remarks
        ])
        
        # Table styling
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Date
            ('ALIGN', (1, 1), (2, -1), 'LEFT'),    # Item, SKU
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),  # Type
            ('ALIGN', (4, 1), (4, -1), 'CENTER'),  # Qty
            ('ALIGN', (5, 1), (-1, -1), 'LEFT'),   # Rest
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
            
            # Padding
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        elements.append(table)
        
        # Footer
        elements.append(Spacer(1, 0.3*inch))
        footer_text = f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        footer = Paragraph(f'<para align=center fontSize=8 textColor="#666666">{footer_text}</para>', styles['Normal'])
        elements.append(footer)
        
        # Build PDF
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, f'✅ PDF report generated with {queryset.count()} movements.')
        return response

    export_movements_to_pdf.short_description = '📄 Export to PDF (with header)'


    def export_movements_by_type_pdf(self, request, queryset):
        """Export movements grouped by type (IN/OUT/ADJUST/RETURN)"""
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="movements_by_type_{datetime.now().strftime("%Y%m%d")}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Header
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=22, textColor=colors.HexColor('#1f4788'), alignment=TA_CENTER, spaceAfter=12)
        
        title = Paragraph("STOCK MOVEMENTS BY TYPE", title_style)
        elements.append(title)
        
        subtitle = Paragraph(f"Period: All Time | Generated: {datetime.now().strftime('%B %d, %Y')}", styles['Normal'])
        subtitle.alignment = TA_CENTER
        elements.append(subtitle)
        elements.append(Spacer(1, 0.3*inch))
        
        # Process each movement type
        from django.db.models import Sum
        
        movement_types = ['IN', 'OUT', 'ADJUST', 'RETURN']
        type_colors = {
            'IN': colors.HexColor('#4caf50'),
            'OUT': colors.HexColor('#f44336'),
            'ADJUST': colors.HexColor('#ff9800'),
            'RETURN': colors.HexColor('#2196f3'),
        }
        
        for mov_type in movement_types:
            movements = queryset.filter(movement_type=mov_type).order_by('-date')
            
            if movements.exists():
                # Section header
                type_display = dict(StockMovement.MOVEMENT_TYPE_CHOICES)[mov_type]
                total_qty = movements.aggregate(Sum('quantity'))['quantity__sum'] or 0
                
                section_header = Paragraph(
                    f'<b>{type_display}</b> - Total Quantity: {total_qty}',
                    styles['Heading2']
                )
                elements.append(section_header)
                elements.append(Spacer(1, 0.1*inch))
                
                # Data table
                data = [['Date', 'Item', 'SKU', 'Quantity', 'Reference', 'Performed By']]
                
                for mov in movements:
                    item_name = mov.stock_item.item_name[:35] + '...' if len(mov.stock_item.item_name) > 35 else mov.stock_item.item_name
                    
                    data.append([
                        mov.date.strftime('%m-%d-%Y'),
                        item_name,
                        mov.stock_item.sku,
                        str(mov.quantity),
                        mov.reference or '-',
                        mov.performed_by or '-',
                    ])
                
                table = Table(data, colWidths=[1*inch, 3*inch, 1*inch, 0.8*inch, 1.5*inch, 1.5*inch])
                
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), type_colors[mov_type]),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                    ('ALIGN', (3, 1), (3, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                
                elements.append(table)
                elements.append(Spacer(1, 0.3*inch))
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, '✅ Movements by type PDF generated.')
        return response

    export_movements_by_type_pdf.short_description = '📊 Export by Type (IN/OUT/ADJUST)'


    def export_recent_movements_pdf(self, request, queryset):
        """Export recent movements (last 30 days)"""
        
        from datetime import timedelta
        
        # Filter last 30 days
        thirty_days_ago = datetime.now().date() - timedelta(days=30)
        recent_movements = StockMovement.objects.filter(date__gte=thirty_days_ago).order_by('-date')
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="recent_movements_30days_{datetime.now().strftime("%Y%m%d")}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Header
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=22, textColor=colors.HexColor('#1f4788'), alignment=TA_CENTER, spaceAfter=12)
        
        title = Paragraph("RECENT STOCK MOVEMENTS (30 DAYS)", title_style)
        elements.append(title)
        
        subtitle = Paragraph(
            f"Period: {thirty_days_ago.strftime('%B %d, %Y')} to {datetime.now().strftime('%B %d, %Y')}<br/>Total Movements: {recent_movements.count()}",
            styles['Normal']
        )
        subtitle.alignment = TA_CENTER
        elements.append(subtitle)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary by type
        from django.db.models import Count, Sum
        
        summary = recent_movements.values('movement_type').annotate(
            count=Count('id'),
            total_qty=Sum('quantity')
        ).order_by('movement_type')
        
        summary_data = [['Movement Type', 'Transactions', 'Total Quantity']]
        for item in summary:
            summary_data.append([
                dict(StockMovement.MOVEMENT_TYPE_CHOICES)[item['movement_type']],
                str(item['count']),
                str(item['total_qty'])
            ])
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#e3f2fd')]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Detailed movements
        elements.append(Paragraph("Detailed Movement History", styles['Heading2']))
        elements.append(Spacer(1, 0.1*inch))
        
        data = [['Date', 'Item', 'SKU', 'Type', 'Qty', 'Reference', 'By']]
        
        for mov in recent_movements[:50]:  # Limit to 50 recent
            item_name = mov.stock_item.item_name[:30] + '...' if len(mov.stock_item.item_name) > 30 else mov.stock_item.item_name
            qty_display = f"+{mov.quantity}" if mov.movement_type == 'IN' else f"-{mov.quantity}"
            
            data.append([
                mov.date.strftime('%m-%d'),
                item_name,
                mov.stock_item.sku,
                mov.movement_type,
                qty_display,
                (mov.reference or '-')[:12],
                (mov.performed_by or '-')[:12],
            ])
        
        table = Table(data, colWidths=[0.7*inch, 2.5*inch, 1*inch, 0.8*inch, 0.6*inch, 1.2*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('ALIGN', (4, 1), (4, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        elements.append(table)
        
        if recent_movements.count() > 50:
            note = Paragraph(
                f'<para align=center fontSize=9 textColor="#999999">Showing 50 most recent of {recent_movements.count()} total movements</para>',
                styles['Normal']
            )
            elements.append(Spacer(1, 0.1*inch))
            elements.append(note)
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        self.message_user(request, f'✅ Recent movements PDF generated ({recent_movements.count()} movements).')
        return response

    export_recent_movements_pdf.short_description = '📅 Export Recent (30 Days)'


    def movement_type_display(self, obj):
        """Display movement type with color coding"""
        colors = {
            'IN': '#28a745',
            'OUT': '#dc3545',
            'ADJUST': '#ffc107',
            'RETURN': '#17a2b8',
        }
        color = colors.get(obj.movement_type, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_movement_type_display()
        )
    movement_type_display.short_description = 'Movement Type'
    
    def quantity_display(self, obj):
        """Display quantity with +/- sign"""
        sign = '+' if obj.movement_type == 'IN' else '-'
        color = '#28a745' if obj.movement_type == 'IN' else '#dc3545'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}{}</span>',
            color,
            sign,
            obj.quantity
        )
    quantity_display.short_description = 'Quantity'
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of stock movements (audit trail)"""
        return False  # Stock movements should not be deleted

# ------------------------------
# REGISTER USER ADMIN
# ------------------------------
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
