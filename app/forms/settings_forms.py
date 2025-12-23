from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, BooleanField, IntegerField
from wtforms.validators import DataRequired, Length, Optional, URL, Email
from wtforms.fields import DateTimeLocalField

class SiteSettingsForm(FlaskForm):
    """Form pengaturan website"""
    site_name = StringField('Nama Website', validators=[
        DataRequired(message='Nama website wajib diisi'),
        Length(min=2, max=100)
    ])
    site_description = TextAreaField('Deskripsi Website', validators=[Optional(), Length(max=500)])
    site_keywords = StringField('Keywords SEO', validators=[Optional(), Length(max=255)])
    logo_url = StringField('URL Logo', validators=[Optional()])
    
    # Social Media
    facebook_url = StringField('Facebook URL', validators=[Optional()])
    twitter_url = StringField('Twitter/X URL', validators=[Optional()])
    instagram_url = StringField('Instagram URL', validators=[Optional()])
    telegram_url = StringField('Telegram URL', validators=[Optional()])
    youtube_url = StringField('YouTube URL', validators=[Optional()])
    
    # Contact
    contact_email = StringField('Email Kontak', validators=[Optional()])
    contact_phone = StringField('Telepon', validators=[Optional(), Length(max=20)])
    contact_address = TextAreaField('Alamat', validators=[Optional()])
    
    # Google Ads
    google_analytics_id = StringField('Google Analytics ID', validators=[Optional()])
    google_adsense_client = StringField('Google AdSense Client ID (ca-pub-xxx)', validators=[Optional()])
    google_adsense_enabled = BooleanField('Aktifkan Google AdSense')
    
    # Features
    enable_forum = BooleanField('Aktifkan Forum')
    enable_comments = BooleanField('Aktifkan Komentar')
    enable_registration = BooleanField('Aktifkan Registrasi')
    enable_chat = BooleanField('Aktifkan Live Chat')
    maintenance_mode = BooleanField('Mode Maintenance')


class BannerForm(FlaskForm):
    """Form banner/slider"""
    title = StringField('Judul Banner', validators=[DataRequired(), Length(min=2, max=200)])
    subtitle = TextAreaField('Subtitle', validators=[Optional(), Length(max=500)])
    image_url = StringField('URL Gambar', validators=[DataRequired()])
    link_url = StringField('URL Link (opsional)', validators=[Optional()])
    link_text = StringField('Teks Tombol', validators=[Optional()], default='Selengkapnya')
    order = IntegerField('Urutan', default=0)
    is_active = BooleanField('Aktif', default=True)


class AdvertisementForm(FlaskForm):
    """Form iklan"""
    name = StringField('Nama Iklan', validators=[DataRequired(), Length(min=2, max=100)])
    ad_type = SelectField('Tipe Iklan', choices=[
        ('manual', 'Manual (Gambar + Link)'),
        ('google_adsense', 'Google AdSense'),
        ('custom_script', 'Custom Script/HTML')
    ], default='manual')
    position = SelectField('Posisi', choices=[
        ('header_banner', 'Header Banner (728x90)'),
        ('sidebar_top', 'Sidebar Atas (300x250)'),
        ('sidebar_bottom', 'Sidebar Bawah (300x250)'),
        ('in_content', 'Dalam Konten'),
        ('before_comments', 'Sebelum Komentar'),
        ('footer', 'Footer'),
        ('popup', 'Popup')
    ], default='sidebar_top')
    
    # Manual ad
    image_url = StringField('URL Gambar Iklan', validators=[Optional()])
    target_url = StringField('URL Target (Link)', validators=[Optional()])
    alt_text = StringField('Alt Text', validators=[Optional()])
    
    # Google AdSense
    ad_slot = StringField('Google AdSense Slot ID', validators=[Optional()])
    ad_format = SelectField('Ad Format', choices=[
        ('auto', 'Auto'),
        ('horizontal', 'Horizontal'),
        ('vertical', 'Vertical'),
        ('rectangle', 'Rectangle')
    ], default='auto')
    
    # Custom Script
    custom_code = TextAreaField('Custom HTML/Script', validators=[Optional()])
    
    # Settings
    responsive = BooleanField('Responsive', default=True)
    show_on_mobile = BooleanField('Tampilkan di Mobile', default=True)
    show_on_desktop = BooleanField('Tampilkan di Desktop', default=True)
    is_active = BooleanField('Aktif', default=True)
    start_date = DateTimeLocalField('Tanggal Mulai', format='%Y-%m-%dT%H:%M', validators=[Optional()])
    end_date = DateTimeLocalField('Tanggal Berakhir', format='%Y-%m-%dT%H:%M', validators=[Optional()])


class APIConfigForm(FlaskForm):
    """Form konfigurasi API"""
    api_key = StringField('API Key', validators=[Optional()])
    api_secret = StringField('API Secret', validators=[Optional()])
    base_url = StringField('Base URL', validators=[Optional()])
    is_active = BooleanField('Aktif', default=True)


class MenuForm(FlaskForm):
    """Form menu navigasi"""
    name = StringField('Nama Menu', validators=[DataRequired(), Length(min=2, max=100)])
    url = StringField('URL', validators=[DataRequired()])
    icon = StringField('Icon (Font Awesome)', validators=[Optional()])
    target = SelectField('Target', choices=[('_self', 'Same Window'), ('_blank', 'New Tab')], default='_self')
    position = SelectField('Posisi', choices=[('header', 'Header'), ('footer', 'Footer')], default='header')
    order = IntegerField('Urutan', default=0)
    is_active = BooleanField('Aktif', default=True)
