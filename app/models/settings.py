from app import db
from datetime import datetime

class SiteSettings(db.Model):
    """Pengaturan website"""
    __tablename__ = 'site_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(100), default='MarkasCoin')
    site_description = db.Column(db.Text, default='Portal Berita Cryptocurrency Indonesia Terpercaya')
    site_keywords = db.Column(db.String(255), default='crypto, bitcoin, cryptocurrency, berita crypto, indonesia')
    logo_url = db.Column(db.String(500), default='https://i.ibb.co.com/v6fbCWNt/20251214-053606.png')
    favicon_url = db.Column(db.String(500))
    
    # Social Media
    facebook_url = db.Column(db.String(255))
    twitter_url = db.Column(db.String(255))
    instagram_url = db.Column(db.String(255))
    telegram_url = db.Column(db.String(255))
    youtube_url = db.Column(db.String(255))
    
    # Contact
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    contact_address = db.Column(db.Text)
    
    # Footer
    footer_text = db.Column(db.Text, default='© 2024 MarkasCoin. Portal Berita Crypto Indonesia.')
    
    # Analytics & Ads
    google_analytics_id = db.Column(db.String(50))
    google_adsense_client = db.Column(db.String(100))
    google_adsense_enabled = db.Column(db.Boolean, default=False)
    
    # Features Toggle
    enable_forum = db.Column(db.Boolean, default=True)
    enable_comments = db.Column(db.Boolean, default=True)
    enable_registration = db.Column(db.Boolean, default=True)
    enable_chat = db.Column(db.Boolean, default=True)
    maintenance_mode = db.Column(db.Boolean, default=False)
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def get_settings():
        settings = SiteSettings.query.first()
        if not settings:
            settings = SiteSettings()
            db.session.add(settings)
            db.session.commit()
        return settings
    
    def __repr__(self):
        return f'<SiteSettings {self.site_name}>'


class Banner(db.Model):
    """Banner/Slider untuk homepage"""
    __tablename__ = 'banners'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subtitle = db.Column(db.String(500))
    image_url = db.Column(db.String(500), nullable=False)
    link_url = db.Column(db.String(500))
    link_text = db.Column(db.String(100), default='Selengkapnya')
    
    # Style
    overlay_color = db.Column(db.String(50), default='rgba(0,0,0,0.5)')
    text_color = db.Column(db.String(20), default='#ffffff')
    
    # Settings
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    
    # Schedule
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def is_valid(self):
        now = datetime.utcnow()
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return self.is_active
    
    @staticmethod
    def get_active_banners():
        banners = Banner.query.filter_by(is_active=True).order_by(Banner.order).all()
        return [b for b in banners if b.is_valid()]
    
    def __repr__(self):
        return f'<Banner {self.title}>'


class Menu(db.Model):
    """Menu navigasi"""
    __tablename__ = 'menus'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    icon = db.Column(db.String(50))
    target = db.Column(db.String(20), default='_self')
    position = db.Column(db.String(20), default='header')
    parent_id = db.Column(db.Integer, db.ForeignKey('menus.id'))
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    children = db.relationship('Menu', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    
    def __repr__(self):
        return f'<Menu {self.name}>'


class Advertisement(db.Model):
    """Iklan"""
    __tablename__ = 'advertisements'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    ad_type = db.Column(db.String(20), default='manual')  # manual, google_adsense, custom_script
    position = db.Column(db.String(50), nullable=False)  # header_banner, sidebar_top, sidebar_bottom, in_content, before_comments, footer, popup
    
    # Manual ad
    image_url = db.Column(db.String(500))
    target_url = db.Column(db.String(500))
    alt_text = db.Column(db.String(200))
    
    # Google AdSense
    ad_slot = db.Column(db.String(100))
    ad_format = db.Column(db.String(50), default='auto')  # auto, horizontal, vertical, rectangle
    
    # Custom Script
    custom_code = db.Column(db.Text)
    
    # Display settings
    width = db.Column(db.String(20), default='100%')
    height = db.Column(db.String(20), default='auto')
    responsive = db.Column(db.Boolean, default=True)
    
    # Statistics
    impressions = db.Column(db.Integer, default=0)
    clicks = db.Column(db.Integer, default=0)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    
    # Targeting
    show_on_mobile = db.Column(db.Boolean, default=True)
    show_on_desktop = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def increment_impression(self):
        self.impressions += 1
        db.session.commit()
    
    def increment_click(self):
        self.clicks += 1
        db.session.commit()
    
    def get_ctr(self):
        if self.impressions == 0:
            return 0
        return round((self.clicks / self.impressions) * 100, 2)
    
    def is_valid(self):
        now = datetime.utcnow()
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return self.is_active
    
    @staticmethod
    def get_ads_by_position(position):
        ads = Advertisement.query.filter_by(position=position, is_active=True).all()
        return [ad for ad in ads if ad.is_valid()]
    
    def render_html(self):
        """Generate HTML untuk iklan"""
        if not self.is_valid():
            return ''
        
        if self.ad_type == 'manual' and self.image_url:
            html = f'''
            <div class="ad-container ad-{self.position}" data-ad-id="{self.id}">
                <a href="{self.target_url or '#'}" target="_blank" rel="noopener sponsored" onclick="trackAdClick({self.id})">
                    <img src="{self.image_url}" alt="{self.alt_text or self.name}" class="w-full h-auto rounded-lg">
                </a>
                <span class="text-xs text-gray-400 mt-1 block">Iklan</span>
            </div>
            '''
        elif self.ad_type == 'google_adsense' and self.ad_slot:
            html = f'''
            <div class="ad-container ad-{self.position}">
                <ins class="adsbygoogle"
                    style="display:block"
                    data-ad-client="{{{{ site_settings.google_adsense_client }}}}"
                    data-ad-slot="{self.ad_slot}"
                    data-ad-format="{self.ad_format}"
                    data-full-width-responsive="{str(self.responsive).lower()}"></ins>
                <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
            </div>
            '''
        elif self.ad_type == 'custom_script' and self.custom_code:
            html = f'''
            <div class="ad-container ad-{self.position}">
                {self.custom_code}
            </div>
            '''
        else:
            html = ''
        
        return html
    
    def __repr__(self):
        return f'<Advertisement {self.name}>'


class APIConfig(db.Model):
    """Konfigurasi API"""
    __tablename__ = 'api_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    display_name = db.Column(db.String(100))
    api_key = db.Column(db.String(255))
    api_secret = db.Column(db.String(255))
    base_url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
    last_error = db.Column(db.Text)
    last_success = db.Column(db.DateTime)
    request_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def get_config(name):
        return APIConfig.query.filter_by(name=name).first()
    
    def log_success(self):
        self.last_success = datetime.utcnow()
        self.last_error = None
        self.request_count += 1
        db.session.commit()
    
    def log_error(self, error_message):
        self.last_error = str(error_message)[:500]
        db.session.commit()
    
    def __repr__(self):
        return f'<APIConfig {self.name}>'
