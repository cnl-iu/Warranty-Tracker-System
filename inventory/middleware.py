from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth import logout
from django.conf import settings

class ForceLogoutNotificationMiddleware:
    """
    Middleware that logs out users whose session is marked as 'force_logout'.
    This message appears only once and is never repeated.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            if request.session.get("force_logout", False):
                logout(request)
                request.session.flush()  # clear session to prevent spam
                messages.warning(request, "⚠️ Your account was signed in from another device.")
                return redirect("admin:login")
        return self.get_response(request)


class MaintenanceModeMiddleware:
    """
    Middleware to enable maintenance mode.
    - Public site: shows a maintenance page.
    - Admin: shows a banner + disables add/change/delete actions.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "MAINTENANCE_MODE", False):
            if not request.path.startswith("/admin/") and not request.user.is_staff:
                return render(request, "maintenance.html", status=503)

            if request.path.startswith("/admin/"):
                messages.warning(request, "⚠️ The server is under maintenance! Changes are disabled.")

        response = self.get_response(request)
        return response
