from django.shortcuts import render
from django.contrib import messages

def permission_denied_view(request, exception=None):
    messages.error(request, "🚫 You don’t have permission to access this page.")
    return render(request, "permission_denied.html", status=403)

