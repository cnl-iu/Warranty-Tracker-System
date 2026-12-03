from django import forms
from .models import Item

class USDateInput(forms.DateInput):
    """Custom date input widget that displays dates in MM-DD-YYYY format"""
    input_type = 'text'
    format = '%m-%d-%Y'
    
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('attrs', {})
        kwargs['attrs'].update({
            'placeholder': 'MM-DD-YYYY',
            'class': 'vDateField',
        })
        super().__init__(*args, **kwargs)


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = '__all__'
        widgets = {
            'purchase_date': USDateInput(),
            'warranty_expiry': USDateInput(),
            'date_tested': USDateInput(),
            'date_delivered': USDateInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Set initial choices for category and dual_sided
        self.fields['category'].widget.attrs.update({'class': 'form-select'})
        self.fields['dual_sided'].widget.attrs.update({'class': 'form-select'})

        # If instance exists, adjust fields based on category
        if self.instance and self.instance.category:
            self.adjust_fields(self.instance.category)

    def adjust_fields(self, category):
        """Set required fields depending on category."""
        printer_fields = ['part_no', 'print_head_no', 'dual_sided', 'date_tested', 'date_delivered']
        biometrics_fields = ['date_tested', 'date_delivered']
        turnstile_fields = ['date_tested', 'date_delivered']

        # Clear all required fields first
        for field_name in self.fields:
            self.fields[field_name].required = False

        # Set required per category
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

        # Adjust required fields dynamically
        if category:
            self.adjust_fields(category)

        # Logic: if status = 'Returned', set category automatically to 'Service Unit'
        if status == 'Returned':
            # Only override category if it's not already 'Service Unit'
            if cleaned_data.get('category') != 'Service Unit':
                cleaned_data['category'] = 'Service Unit'

        return cleaned_data
    
    def save(self, commit=True):
        item = super().save(commit=False)
        
        # Custom logic: if status = Returned, move category to Service Unit
        if item.status == 'Returned':
            item.category = 'Service Unit'
        
        if commit:
            item.save()
        return item