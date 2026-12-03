from django import forms
from django.utils.safestring import mark_safe
from datetime import date
from .models import Item, ServiceRepair, RMA, TradeIn

# ===================================================================
# ✅ Custom Date Widget with Datepicker
# ===================================================================
class USDateInput(forms.DateInput):
    """Custom date input widget that displays dates in MM-DD-YYYY format WITH datepicker"""
    input_type = 'text'
    format_key = '%m-%d-%Y'
    
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('attrs', {})
        kwargs['attrs'].update({
            'placeholder': 'MM-DD-YYYY',
            'class': 'vDateField datepicker-us',
            'autocomplete': 'off',
        })
        kwargs['format'] = self.format_key
        super().__init__(*args, **kwargs)
    
    def format_value(self, value):
        """Override format_value to display dates in MM-DD-YYYY"""
        if value is None:
            return ''
        if isinstance(value, str):
            try:
                from django.utils.dateparse import parse_date
                value = parse_date(value)
                if value is None:
                    return ''
            except (ValueError, TypeError):
                return value
        if isinstance(value, date):
            return value.strftime(self.format_key)
        return value
    
    def render(self, name, value, attrs=None, renderer=None):
        html = super().render(name, value, attrs, renderer)
        js = mark_safe('''
        <script type="text/javascript">
        (function($) {
            $(document).ready(function() {
                $('.datepicker-us').datepicker({
                    dateFormat: 'mm-dd-yy',
                    changeMonth: true,
                    changeYear: true,
                    yearRange: '1900:2100',
                    showButtonPanel: true
                });
            });
        })(django.jQuery);
        </script>
        ''')
        return html + js
    
    class Media:
        css = {'all': ('https://code.jquery.com/ui/1.13.2/themes/base/jquery-ui.css',)}
        js = ('https://code.jquery.com/ui/1.13.2/jquery-ui.min.js',)


# ===================================================================
# ✅ Base Form with Date Formatting
# ===================================================================
class BaseDateForm(forms.ModelForm):
    """Base form that automatically applies USDateInput to ALL DateFields"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Auto-apply date widget to all DateFields
        for field_name, field in self.fields.items():
            if isinstance(field, forms.DateField):
                field.widget = USDateInput()
                field.input_formats = ['%m-%d-%Y', '%m/%d/%Y', '%Y-%m-%d']


# ===================================================================
# ✅ ITEM FORM - FIXED
# ===================================================================
class ItemForm(BaseDateForm):
    """Form for Item model with automatic date formatting"""
    
    class Meta:
        model = Item
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ✅ Make purchase_date required (prevents NULL error)
        if 'purchase_date' in self.fields:
            self.fields['purchase_date'].required = True
            self.fields['purchase_date'].widget.attrs['required'] = 'required'
        
        # ✅ Check if field exists before accessing (prevents KeyError)
        if 'category' in self.fields:
            self.fields['category'].widget.attrs.update({'class': 'form-select'})
        
        if 'dual_sided' in self.fields:
            self.fields['dual_sided'].widget.attrs.update({'class': 'form-select'})
        
        # If instance exists and has category, adjust fields
        if self.instance and self.instance.pk and hasattr(self.instance, 'category') and self.instance.category:
            self.adjust_fields(self.instance.category)

    def adjust_fields(self, category):
        """Set required fields depending on category."""
        printer_fields = ['part_no', 'print_head_no', 'dual_sided', 'date_tested', 'date_delivered']
        biometrics_fields = ['date_tested', 'date_delivered']
        turnstile_fields = ['date_tested', 'date_delivered']
        
        # Make all fields optional first (except purchase_date)
        for field_name in self.fields:
            if field_name != 'purchase_date':  # Keep purchase_date required
                self.fields[field_name].required = False
        
        # Set required fields based on category
        if category == 'Printer':
            for field_name in printer_fields:
                if field_name in self.fields:
                    self.fields[field_name].required = True
        elif category == 'Biometrics':
            for field_name in biometrics_fields:
                if field_name in self.fields:
                    self.fields[field_name].required = True
        elif category == 'Turnstile':
            for field_name in turnstile_fields:
                if field_name in self.fields:
                    self.fields[field_name].required = True

    def clean(self):
        """Extra validation and automatic category update for 'Returned' status."""
        cleaned_data = super().clean()
        category = cleaned_data.get('category')
        status = cleaned_data.get('status')
        
        # Validate purchase_date is present
        if not cleaned_data.get('purchase_date'):
            self.add_error('purchase_date', 'Purchase date is required.')
        
        if category:
            self.adjust_fields(category)
        
        if status == 'Returned':
            if cleaned_data.get('category') != 'Service Unit':
                cleaned_data['category'] = 'Service Unit'
        
        return cleaned_data
    
    def save(self, commit=True):
        item = super().save(commit=False)
        if item.status == 'Returned':
            item.category = 'Service Unit'
        if commit:
            item.save()
        return item


# ===================================================================
# ✅ SERVICE REPAIR FORM
# ===================================================================
class ServiceRepairForm(BaseDateForm):
    """Form for ServiceRepair model with automatic date formatting"""
    
    class Meta:
        model = ServiceRepair
        fields = '__all__'


# ===================================================================
# ✅ RMA FORM
# ===================================================================
class RMAForm(BaseDateForm):
    """Form for RMA model with automatic date formatting"""
    
    class Meta:
        model = RMA
        fields = '__all__'


# ===================================================================
# ✅ TRADE-IN FORM
# ===================================================================
class TradeInForm(BaseDateForm):
    """Form for TradeIn model with automatic date formatting"""
    
    class Meta:
        model = TradeIn
        fields = '__all__'