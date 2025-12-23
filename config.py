import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Konfigurasi dasar aplikasi MarkasCoin"""
    
    # Flask Config
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'markascoin-dev-key-2024'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///markascoin.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 300,
        'pool_pre_ping': True,
    }
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    
    # Upload
    UPLOAD_FOLDER = 'app/static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Cache
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # API Keys
    CRYPTOPANIC_API_KEY = os.environ.get('CRYPTOPANIC_API_KEY', '')
    COINGECKO_API_URL = os.environ.get('COINGECKO_API_URL', 'https://api.coingecko.com/api/v3')
    NEWS_API_KEY = os.environ.get('NEWS_API_KEY', '')
    
    # Site Settings
    SITE_NAME = os.environ.get('SITE_NAME', 'MarkasCoin')
    SITE_URL = os.environ.get('SITE_URL', 'http://localhost:5000')
    SITE_DESCRIPTION = os.environ.get('SITE_DESCRIPTION', 'Portal Berita Cryptocurrency Indonesia')
    LOGO_URL = os.environ.get('LOGO_URL', 'https://i.ibb.co.com/v6fbCWNt/20251214-053606.png')
    
    # Pagination
    POSTS_PER_PAGE = 12
    COMMENTS_PER_PAGE = 20
    
    # Rate Limiting
    RATELIMIT_DEFAULT = "200 per day"
    RATELIMIT_STORAGE_URL = "memory://"


class DevelopmentConfig(Config):
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    DEBUG = False
    FLASK_ENV = 'production'
    SESSION_COOKIE_SECURE = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
