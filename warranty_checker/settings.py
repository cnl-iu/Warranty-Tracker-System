from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'your-secret-key'
DEBUG = True
ALLOWED_HOSTS = ['*']

# Show popup to either superusers only or both staff & superusers
WARRANTY_POPUP_VISIBLE_TO = "staff_and_superuser"
# or
# WARRANTY_POPUP_VISIBLE_TO = "superuser"

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

MAINTENANCE_MODE = False

# ==========================
# ✅ Auth Redirect Settings
# ==========================
LOGIN_REDIRECT_URL = '/admin/'
LOGOUT_REDIRECT_URL = '/admin/login/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# ==========================
# ✅ Installed Applications
# ==========================
INSTALLED_APPS = [
    'jazzmin',  # Beautiful admin dashboard
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'import_export',
    'inventory',  # Your custom app
]

# ==========================
# ✅ Middleware
# ==========================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    # Custom middlewares
    'inventory.middleware.ForceLogoutNotificationMiddleware',
    'inventory.middleware.MaintenanceModeMiddleware',
]


# ==========================
# ✅ Core Django Settings
# ==========================
ROOT_URLCONF = 'warranty_checker.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # 👇 Add this so Django can find your custom templates (e.g. permission_denied.html)
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'warranty_checker.wsgi.application'

# ==========================
# ✅ Database Configuration
# ==========================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'myproject_db',
        'USER': 'myproject_user',
        'PASSWORD': 'strongpassword',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}


# ==========================
# ✅ Localization & Timezone
# ==========================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Manila'
USE_I18N = True
USE_TZ = True

# ==========================
# 📅 Date Format Settings (US Format)
# ==========================
DATE_FORMAT = 'm-d-Y'  # MM-DD-YYYY
SHORT_DATE_FORMAT = 'm-d-Y'  # MM-DD-YYYY
DATE_INPUT_FORMATS = [
    '%m-%d-%Y',  # 01-31-2026
    '%m/%d/%Y',  # 01/31/2026
    '%m/%d/%y',  # 01/31/26
    '%Y-%m-%d',  # 2026-01-31 (fallback for compatibility)
]

# This makes Django admin use the US date format
USE_L10N = False  # Disable localization to use custom formats

# ==========================
# ✅ Static Files
# ==========================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================
# 🎨 Jazzmin Admin Settings
# ==========================
JAZZMIN_SETTINGS = {
    "custom_css": "css/admin_fix.css",
    "site_title": "Warranty Tracker Admin",
    "site_header": "Warranty Tracker",
    "site_brand": "Inventory",
    "site_logo": "images/LOGIN_SITE.png",  # can be .ico, .jpg, or .png
    "site_logo_classes": "brand-image shadow-none",
    "welcome_sign": "Welcome to Warranty Tracker Admin",
    "copyright": "Warranty Tracker System",

    # Search bar for these models
    #"search_model": ["inventory.Item"],

    # Custom icons for models
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "inventory.Item": "fas fa-print", 
        "inventory.ServiceRepair": "fas fa-tools",
        "inventory.RMA": "fas fa-undo-alt",
        "inventory.TradeIn": "fas fa-exchange-alt",
        "inventory.Stock": "fas fa-warehouse",
        "inventory.StockMovement": "fas fa-dolly",        
    },

    # Sidebar customization
    "topmenu_links": [
        {"name": "Dashboard", "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "Add Item", "url": "/admin/inventory/item/add/", "permissions": ["inventory.add_item"]},
        {"name": "Inventory", "url": "/admin/inventory/item/", "permissions": ["inventory.view_item"]},
        {"name": "Search", "url": "/inventory/search/", "permissions": ["auth.view_user"]},

    ],

    "custom_links": {
        "inventory": [{
            "name": "QR Scanner", 
            "url": "/inventory/qr-scan/", 
            "icon": "fas fa-qrcode",
            "permissions": ["auth.view_user"]
        },
        {
            "name": "Search", 
            "url": "/inventory/search/", 
            "icon": "fas fa-search",
            "permissions": ["auth.view_user"]
        }]
    },

    # UI tweaks
    "show_sidebar": True,
    "navigation_expanded": True,
    "hide_models": [],
}

# ==========================
# 🎨 Jazzmin UI Theme Tweaks
# ==========================
JAZZMIN_UI_TWEAKS = {
    "theme": "darkly",  # dark blue theme
    "navbar": "navbar-dark navbar-primary",
    "sidebar": "sidebar-dark-primary",
    "accent": "accent-orange",
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-outline-secondary",
        "info": "btn-info",
        "success": "btn-success",
        "warning": "btn-warning",
        "danger": "btn-danger",
    },
    "body_small_text": False,
    "brand_colour": "navbar-primary",
    "navbar_fixed": True,
    "sidebar_fixed": True,
    "footer_fixed": False,
}
CSRF_TRUSTED_ORIGINS = []