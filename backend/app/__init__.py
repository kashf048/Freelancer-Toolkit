from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from pymongo import MongoClient
import certifi
from .config import Config

# Global MongoDB client
mongo_client = None
db = None

def get_db():
    """Get the database instance"""
    global db
    return db

def create_app():
    """Create and configure the Flask application"""
    global mongo_client, db
    
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize CORS
    CORS(app, 
         origins=app.config['CORS_ORIGINS'].split(','),
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
    
    # Initialize JWT
    jwt = JWTManager(app)
    
    # Initialize MongoDB
    mongo_client = MongoClient(app.config['MONGODB_URI'], tlsCAFile=certifi.where())
    db = mongo_client.get_database()
    
    # Create indexes
    create_indexes(db)
    
    # Initialize Cloudinary
    from .utils.cloudinary_helper import init_cloudinary
    init_cloudinary(app)
    
    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.clients import clients_bp
    from .routes.projects import projects_bp
    from .routes.invoices import invoices_bp
    from .routes.documents import documents_bp
    from .routes.events import events_bp
    from .routes.payments import payments_bp
    from .routes.settings import settings_bp
    from .routes.admin import admin_bp
    from .routes.dashboard import dashboard_bp
    from .routes.time_tracking import time_tracking_bp
    from .routes.notifications import notifications_bp
    from .routes.reports import reports_bp
    from .routes.uploads import uploads_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(clients_bp, url_prefix='/api/clients')
    app.register_blueprint(projects_bp, url_prefix='/api/projects')
    app.register_blueprint(invoices_bp, url_prefix='/api/invoices')
    app.register_blueprint(documents_bp, url_prefix='/api/documents')
    app.register_blueprint(events_bp, url_prefix='/api/events')
    app.register_blueprint(payments_bp, url_prefix='/api/payments')
    app.register_blueprint(settings_bp, url_prefix='/api/settings')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(time_tracking_bp, url_prefix='/api/time-tracking')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(uploads_bp, url_prefix='/api/uploads')
    
    # Health check route
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'message': 'Freelancer Toolkit API is running'}
    
    return app

def create_indexes(db):
    """Create database indexes for better query performance"""
    # Users indexes
    db.users.create_index('email', unique=True)
    
    # Clients indexes
    db.clients.create_index('user_id')
    db.clients.create_index('email')
    
    # Projects indexes
    db.projects.create_index('user_id')
    db.projects.create_index('client_id')
    db.projects.create_index('status')
    
    # Invoices indexes
    db.invoices.create_index('user_id')
    db.invoices.create_index('client_id')
    db.invoices.create_index('project_id')
    db.invoices.create_index('status')
    db.invoices.create_index('number', unique=True)
    
    # Documents indexes
    db.documents.create_index('user_id')
    db.documents.create_index('type')
    
    # Events indexes
    db.events.create_index('user_id')
    db.events.create_index('date')
    
    # Payments indexes
    db.payments.create_index('user_id')
    db.payments.create_index('invoice_id')
    
    # Tools indexes
    db.tools.create_index('name')
    db.tools.create_index('category')
    
    # Time entries indexes
    db.time_entries.create_index('user_id')
    db.time_entries.create_index('project_id')
    db.time_entries.create_index('date')
    
    # Notifications indexes
    db.notifications.create_index('user_id')
    db.notifications.create_index([('user_id', 1), ('isRead', 1)])
