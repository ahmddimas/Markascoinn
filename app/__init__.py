from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_caching import Cache
from flask_compress import Compress
from flask_wtf.csrf import CSRFProtect
from config import config
import os

# Inisialisasi extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
socketio = SocketIO()
cache = Cache()
compress = Compress()
csrf = CSRFProtect()

def create_app(config_name='default'):
    """Factory pattern untuk membuat aplikasi Flask"""
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Inisialisasi extensions dengan app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')
    cache.init_app(app)
    compress.init_app(app)
    csrf.init_app(app)
    
    # Konfigurasi login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Silakan login untuk mengakses halaman ini.'
    login_manager.login_message_category = 'info'
    
    # Buat folder upload jika belum ada
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.api import api_bp
    from app.routes.forum import forum_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(forum_bp, url_prefix='/forum')
    
    # Context processor untuk template
    @app.context_processor
    def inject_site_config():
        from app.models.settings import SiteSettings
        settings = SiteSettings.get_settings()
        return {
            'site_name': settings.site_name if settings else app.config['SITE_NAME'],
            'site_logo': settings.logo_url if settings else app.config['LOGO_URL'],
            'site_description': settings.site_description if settings else app.config['SITE_DESCRIPTION'],
        }
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app
