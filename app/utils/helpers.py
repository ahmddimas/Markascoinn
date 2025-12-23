from functools import wraps
from flask import flash, redirect, url_for, request, current_app
from flask_login import current_user
from datetime import datetime, timedelta
import pytz
import re
import os
from werkzeug.utils import secure_filename
import hashlib

def admin_required(f):
    """Decorator untuk halaman admin only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        if not current_user.is_admin():
            flash('Akses ditolak. Anda bukan administrator.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def moderator_required(f):
    """Decorator untuk halaman moderator"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        if not current_user.is_moderator():
            flash('Akses ditolak. Anda bukan moderator.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def format_datetime(dt, format='%d %B %Y, %H:%M WIB'):
    """Format datetime ke zona waktu Indonesia"""
    if dt is None:
        return '-'
    
    try:
        tz = pytz.timezone('Asia/Jakarta')
        if dt.tzinfo is None:
            dt = pytz.utc.localize(dt)
        local_dt = dt.astimezone(tz)
        
        # Mapping bulan Indonesia
        months_id = {
            'January': 'Januari', 'February': 'Februari', 'March': 'Maret',
            'April': 'April', 'May': 'Mei', 'June': 'Juni',
            'July': 'Juli', 'August': 'Agustus', 'September': 'September',
            'October': 'Oktober', 'November': 'November', 'December': 'Desember'
        }
        
        result = local_dt.strftime(format)
        for en, id_month in months_id.items():
            result = result.replace(en, id_month)
        return result
    except Exception:
        return str(dt)

def time_ago(dt):
    """Hitung waktu relatif"""
    if dt is None:
        return '-'
    
    try:
        now = datetime.utcnow()
        if dt.tzinfo:
            now = pytz.utc.localize(now)
            if dt.tzinfo != pytz.utc:
                dt = dt.astimezone(pytz.utc)
        
        diff = now - dt
        seconds = diff.total_seconds()
        
        if seconds < 0:
            return 'Baru saja'
        elif seconds < 60:
            return 'Baru saja'
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f'{minutes} menit lalu'
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f'{hours} jam lalu'
        elif seconds < 604800:
            days = int(seconds / 86400)
            return f'{days} hari lalu'
        elif seconds < 2592000:
            weeks = int(seconds / 604800)
            return f'{weeks} minggu lalu'
        elif seconds < 31536000:
            months = int(seconds / 2592000)
            return f'{months} bulan lalu'
        else:
            years = int(seconds / 31536000)
            return f'{years} tahun lalu'
    except Exception:
        return str(dt)

def format_number(num):
    """Format angka dengan pemisah ribuan"""
    if num is None:
        return '0'
    try:
        num = float(num)
        if num >= 1000000000:
            return f'{num/1000000000:.1f}M'
        elif num >= 1000000:
            return f'{num/1000000:.1f}Jt'
        elif num >= 1000:
            return f'{num/1000:.1f}Rb'
        return str(int(num))
    except (ValueError, TypeError):
        return '0'

def format_currency(amount, currency='IDR'):
    """Format mata uang"""
    if amount is None:
        return 'Rp 0'
    try:
        amount = float(amount)
        if currency == 'IDR':
            if amount >= 1000000000000:
                return f'Rp {amount/1000000000000:.2f} T'
            elif amount >= 1000000000:
                return f'Rp {amount/1000000000:.2f} M'
            elif amount >= 1000000:
                return f'Rp {amount/1000000:.2f} Jt'
            else:
                return f'Rp {amount:,.0f}'.replace(',', '.')
        elif currency == 'USD':
            return f'${amount:,.2f}'
        return str(amount)
    except (ValueError, TypeError):
        return 'Rp 0'

def format_percent(value, decimals=2):
    """Format persentase"""
    if value is None:
        return '0%'
    try:
        value = float(value)
        sign = '+' if value > 0 else ''
        return f'{sign}{value:.{decimals}f}%'
    except (ValueError, TypeError):
        return '0%'

def allowed_file(filename):
    """Cek ekstensi file yang diizinkan"""
    allowed = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

def save_image(file, folder='uploads', max_size=(1200, 800)):
    """Simpan dan resize gambar"""
    if not file or not file.filename:
        return None
    
    if not allowed_file(file.filename):
        return None
    
    try:
        from PIL import Image
        import io
        
        filename = secure_filename(file.filename)
        name, ext = os.path.splitext(filename)
        unique_name = f"{name}_{hashlib.md5(str(datetime.now().timestamp()).encode()).hexdigest()[:8]}{ext}"
        
        upload_path = os.path.join(current_app.root_path, 'static', 'uploads', folder)
        os.makedirs(upload_path, exist_ok=True)
        
        filepath = os.path.join(upload_path, unique_name)
        
        img = Image.open(file)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        img.save(filepath, quality=85, optimize=True)
        return unique_name
    except Exception as e:
        print(f"Error saving image: {e}")
        return None

def sanitize_html(content):
    """Bersihkan HTML berbahaya"""
    if not content:
        return ''
    try:
        import bleach
        allowed_tags = [
            'p', 'br', 'strong', 'b', 'em', 'i', 'u', 's', 
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
            'ul', 'ol', 'li', 'blockquote', 'pre', 'code', 
            'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 
            'hr', 'div', 'span'
        ]
        allowed_attrs = {
            'a': ['href', 'title', 'target', 'rel'],
            'img': ['src', 'alt', 'title', 'width', 'height'],
            'div': ['class'],
            'span': ['class'],
            'p': ['class'],
            'pre': ['class'],
            'code': ['class'],
        }
        return bleach.clean(content, tags=allowed_tags, attributes=allowed_attrs, strip=True)
    except ImportError:
        # Fallback: basic HTML tag removal for dangerous tags
        import re
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'on\w+="[^"]*"', '', content, flags=re.IGNORECASE)
        return content

def truncate_text(text, length=150, suffix='...'):
    """Potong teks dengan panjang tertentu"""
    if not text:
        return ''
    # Hapus HTML tags
    text = re.sub(r'<[^>]+>', '', str(text))
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= length:
        return text
    return text[:length].rsplit(' ', 1)[0] + suffix

def generate_meta_description(content, max_length=160):
    """Generate meta description dari konten"""
    return truncate_text(content, max_length)

def get_client_ip():
    """Dapatkan IP address client"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr or '127.0.0.1'
