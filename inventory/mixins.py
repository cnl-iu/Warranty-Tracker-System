# inventory/mixins.py
from django.conf import settings

class MaintenanceAdminMixin:
    """Mixin for ModelAdmin to disable actions during maintenance mode"""
    
    def has_add_permission(self, request):
        if getattr(settings, "MAINTENANCE_MODE", False):
            return False
        return super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        if getattr(settings, "MAINTENANCE_MODE", False):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if getattr(settings, "MAINTENANCE_MODE", False):
            return False
        return super().has_delete_permission(request, obj)
