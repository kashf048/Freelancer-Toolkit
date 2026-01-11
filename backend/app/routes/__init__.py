from .auth import auth_bp
from .clients import clients_bp
from .projects import projects_bp
from .invoices import invoices_bp
from .documents import documents_bp
from .events import events_bp
from .payments import payments_bp
from .settings import settings_bp
from .admin import admin_bp
from .dashboard import dashboard_bp
from .time_tracking import time_tracking_bp
from .notifications import notifications_bp
from .reports import reports_bp
from .uploads import uploads_bp

__all__ = [
    'auth_bp', 'clients_bp', 'projects_bp', 'invoices_bp',
    'documents_bp', 'events_bp', 'payments_bp', 'settings_bp', 'admin_bp',
    'dashboard_bp', 'time_tracking_bp', 'notifications_bp', 'reports_bp', 'uploads_bp'
]

