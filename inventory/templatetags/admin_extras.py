from django import template
from django.utils.html import format_html
import json

register = template.Library()


@register.filter
def format_change_message(value):
    """
    Format Django admin change message from JSON to readable text
    
    Converts:
        [{"changed": {"fields": ["Delivery Receipt No."]}}]
    To:
        Change Delivery Receipt No.
    """
    if not value:
        return ""
    
    try:
        # Try to parse as JSON
        changes = json.loads(value)
        
        messages = []
        
        for change in changes:
            if 'added' in change:
                messages.append("Added")
            
            elif 'changed' in change:
                fields = change['changed'].get('fields', [])
                if fields:
                    field_names = ', '.join(fields)
                    messages.append(f"Change {field_names}")  # Using "Change" as requested
                else:
                    messages.append("Changed")
            
            elif 'deleted' in change:
                messages.append("Deleted")
        
        return '. '.join(messages) if messages else value
    
    except (json.JSONDecodeError, TypeError, KeyError):
        # If not JSON or malformed, return as-is
        return value
