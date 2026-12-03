from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_item, name='add_item'),
    path('inventory/', views.inventory_list, name='inventory_list'),
    
    # Session check for multi-login alerts
    path('session-check/', views.session_check, name='session_check'),
    
    # Global Search
    path('search/', views.global_search, name='global_search'),
    
    # ✅ QR Code Scanner (NEW)
    path('qr-scan/', views.qr_scan_view, name='qr_scan'),
    path('qr-scan/process/', views.qr_scan_process, name='qr_scan_process'),
]