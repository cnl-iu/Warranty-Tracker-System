from import_export import resources, fields, widgets
from django.core.exceptions import ValidationError
from tablib import Dataset
from .models import Item
from datetime import datetime


class ItemResource(resources.ModelResource):
    """
    Handles import/export for Item with support for readable headers,
    duplicate skipping, validation, and both CSV/XLSX compatibility.
    """

    # 🧭 Column mappings — links model fields to user-friendly headers
    serial_number = fields.Field(
        attribute='serial_number', 
        column_name='Serial Number'
    )
    model_name = fields.Field(
        attribute='model_name', 
        column_name='Model Name'
    )
    category = fields.Field(
        attribute='category', 
        column_name='Category'
    )
    company = fields.Field(
        attribute='company', 
        column_name='Company'
    )
    purchase_date = fields.Field(
        attribute='purchase_date', 
        column_name='Purchase Date',
        widget=widgets.DateWidget(format='%m-%d-%y')
    )
    warranty_months = fields.Field(
        attribute='warranty_months', 
        column_name='Warranty (Months)'
    )
    warranty_expiry = fields.Field(
        attribute='warranty_expiry', 
        column_name='Warranty Expiry',
        widget=widgets.DateWidget(format='%m-%d-%y')
    )
    print_head_no = fields.Field(
        attribute='print_head_no', 
        column_name='Print Head No.'
    )
    part_no = fields.Field(
        attribute='part_no', 
        column_name='Part No.'
    )
    date_tested = fields.Field(
        attribute='date_tested', 
        column_name='Date Tested',
        widget=widgets.DateWidget(format='%m-%d-%y')
    )
    date_delivered = fields.Field(
        attribute='date_delivered', 
        column_name='Date Delivered',
        widget=widgets.DateWidget(format='%m-%d-%y')
    )
    dual_sided = fields.Field(
        attribute='dual_sided', 
        column_name='Dual Sided/Single Sided'
    )
    remarks = fields.Field(
        attribute='remarks', 
        column_name='Remarks'
    )
    prepared_by = fields.Field(
        attribute='prepared_by', 
        column_name='Prepared By'
    )
    status = fields.Field(
        attribute='status', 
        column_name='Status'
    )

    class Meta:
        model = Item
        import_id_fields = ['serial_number']
        fields = (
            'serial_number', 'model_name', 'category', 'company', 
            'purchase_date', 'warranty_months', 'warranty_expiry', 
            'print_head_no', 'part_no', 'date_tested', 'date_delivered', 
            'dual_sided', 'remarks', 'prepared_by', 'status'
        )
        skip_unchanged = True
        report_skipped = True
        clean_model_instances = True
        export_order = fields

    @classmethod
    def normalize_headers(cls, headers):
        """Helper method to normalize headers"""
        normalized_headers = []
        for h in headers:
            # Strip whitespace and convert snake_case to Title Case
            normalized = h.strip().replace('_', ' ').title()
            
            # Handle special formatting cases
            if normalized == 'Warranty Months':
                normalized = 'Warranty (Months)'
            elif normalized == 'Dual Sided':
                normalized = 'Dual Sided/Single Sided'
            elif normalized == 'Print Head No':
                normalized = 'Print Head No.'
            elif normalized == 'Part No':
                normalized = 'Part No.'
            
            normalized_headers.append(normalized)
        
        return normalized_headers

    def before_import(self, dataset, **kwargs):
        """Normalize headers before validation"""
        if not dataset.headers:
            raise ValidationError("No headers found in the file.")
        
        dataset.headers = self.normalize_headers(dataset.headers)
        print(f"📋 Normalized headers: {dataset.headers}")

    def before_import_row(self, row, **kwargs):
        """
        Validate and clean data before importing each row.
        This runs for every row in the import file.
        Color-coded error messages for easy identification.
        """
        # Helper function to safely get and strip values
        def safe_get(key, default=''):
            value = row.get(key, default)
            if value is None:
                return ''
            return str(value).strip()

        # 🔴 Validate Model Name (RED = Critical Field)
        valid_models = [
            'Pointman Nuvia N20', 'Pointman Nuvia N30',
            'Zebra ZXP Series 3', 'Zebra ZXP Series 7',
            'Magicard 300 Neo', 'Magicard 360 Neo', 'Magicard Ultima',
            'DNP CX-D80'
        ]
        
        model_name = safe_get('Model Name')
        if model_name and model_name not in valid_models:
            raise ValidationError(
                f"🔴 INVALID MODEL NAME: '{model_name}'\n"
                f"✅ Must be EXACTLY one of:\n"
                f"   • Pointman Nuvia N20\n"
                f"   • Pointman Nuvia N30\n"
                f"   • Zebra ZXP Series 3\n"
                f"   • Zebra ZXP Series 7\n"
                f"   • Magicard 300 Neo\n"
                f"   • Magicard 360 Neo\n"
                f"   • Magicard Ultima\n"
                f"   • DNP CX-D80"
            )

        # 🟠 Validate Company (ORANGE = Important Field)
        valid_companies = [
            'ARB Logography', 'ARB Technical Asset',
            'Provincial Government of Isabela (Capitol)',
            'Easytrip', 'SCMC', 'ELID', 'Private Corporation', 'Other'
        ]
        
        company = safe_get('Company')
        if company and company not in valid_companies:
            raise ValidationError(
                f"🟠 INVALID COMPANY: '{company}'\n"
                f"✅ Must be EXACTLY one of:\n"
                f"   • ARB Logography\n"
                f"   • ARB Technical Asset\n"
                f"   • Provincial Government of Isabela (Capitol)\n"
                f"   • Easytrip\n"
                f"   • SCMC\n"
                f"   • ELID\n"
                f"   • Private Corporation\n"
                f"   • Other"
            )

        # 🟡 Validate Category (YELLOW = Moderate Field)
        valid_categories = ['Printer', 'Biometrics', 'Turnstile', 'Service Unit']
        category = safe_get('Category')
        if category and category not in valid_categories:
            raise ValidationError(
                f"🟡 INVALID CATEGORY: '{category}'\n"
                f"✅ Must be one of:\n"
                f"   • Printer\n"
                f"   • Biometrics\n"
                f"   • Turnstile\n"
                f"   • Service Unit"
            )

        # 🔵 Validate Status (BLUE = Status Field)
        valid_statuses = ['Warranty', 'Expired', 'Borrow', 'Returned']
        status = safe_get('Status')
        if status and status not in valid_statuses:
            raise ValidationError(
                f"🔵 INVALID STATUS: '{status}'\n"
                f"✅ Must be one of:\n"
                f"   • Warranty\n"
                f"   • Expired\n"
                f"   • Borrow\n"
                f"   • Returned"
            )

        # 🟣 Validate Dual Sided (PURPLE = Optional Field)
        dual_sided = safe_get('Dual Sided/Single Sided')
        if dual_sided and dual_sided not in ['Single Sided', 'Dual Sided', '']:
            raise ValidationError(
                f"🟣 INVALID DUAL SIDED VALUE: '{dual_sided}'\n"
                f"✅ Must be either:\n"
                f"   • Single Sided\n"
                f"   • Dual Sided\n"
                f"   • (leave empty if not applicable)"
            )

        # Set default company if empty
        if not company:
            row['Company'] = 'ARB Logography'

        # 🟢 Validate Warranty Months (GREEN = Number Field)
        warranty_months = safe_get('Warranty (Months)')
        if warranty_months:
            try:
                months = int(warranty_months)
                if months < 0:
                    raise ValidationError(
                        f"🟢 INVALID WARRANTY MONTHS: {months}\n"
                        f"✅ Must be a positive number (0 or greater)\n"
                        f"   Examples: 0, 12, 24, 36"
                    )
            except ValueError:
                raise ValidationError(
                    f"🟢 INVALID WARRANTY MONTHS FORMAT: '{warranty_months}'\n"
                    f"✅ Must be a whole number\n"
                    f"   Examples: 0, 12, 24, 36\n"
                    f"   ❌ Do not use: text, decimals, or special characters"
                )

    def skip_row(self, instance, original, row, import_validation_errors=None):
        """
        Skip rows where an Item with the same serial_number already exists.
        """
        if instance and instance.pk is None:
            if Item.objects.filter(serial_number=instance.serial_number).exists():
                print(f"⏩ Skipping duplicate: {instance.serial_number}")
                return True
        return False

    def after_import_row(self, row, row_result, **kwargs):
        """
        Called after a row is successfully imported.
        Can be used for logging or additional processing.
        """
        if row_result.import_type == 'new':
            print(f"✅ Imported: {row.get('Serial Number')} - {row.get('Model Name')}")
        elif row_result.import_type == 'skip':
            print(f"⏩ Skipped: {row.get('Serial Number')} (already exists)")

    def dehydrate_purchase_date(self, item):
        """Format purchase date for export"""
        if item.purchase_date:
            return item.purchase_date.strftime('%m-%d-%y')
        return ''

    def dehydrate_warranty_expiry(self, item):
        """Format warranty expiry for export"""
        if item.warranty_expiry:
            return item.warranty_expiry.strftime('%m-%d-%y')
        return ''

    def dehydrate_date_tested(self, item):
        """Format date tested for export"""
        if item.date_tested:
            return item.date_tested.strftime('%m-%d-%y')
        return ''

    def dehydrate_date_delivered(self, item):
        """Format date delivered for export"""
        if item.date_delivered:
            return item.date_delivered.strftime('%m-%d-%y')
        return ''
    




