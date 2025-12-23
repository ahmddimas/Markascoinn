from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user, login_required
from app import db
from app.models.user import User
from app.models.news import News, NewsCategory
from app.models.forum import ForumPost, ForumComment, ForumCategory
from app.models.settings import SiteSettings, Advertisement, APIConfig, Menu, Banner
from app.forms.news_forms import NewsForm, CategoryForm
from app.forms.forum_forms import ForumCategoryForm
from app.forms.settings_forms import SiteSettingsForm, AdvertisementForm, APIConfigForm, MenuForm, BannerForm
from app.utils.helpers import save_image, sanitize_html
from app.services.news_service import NewsService
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

@admin_bp.before_request
@login_required
def before_request():
    if not current_user.is_admin():
        flash('Akses ditolak.', 'danger')
        return redirect(url_for('main.index'))

# ===== DASHBOARD =====
@admin_bp.route('/')
def dashboard():
    stats = {
        'total_news': News.query.count(),
        'published_news': News.query.filter_by(status='published').count(),
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'total_posts': ForumPost.query.count(),
        'total_comments': ForumComment.query.count(),
        'total_banners': Banner.query.count(),
        'total_ads': Advertisement.query.count(),
    }
    
    recent_news = News.query.order_by(News.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    api_configs = APIConfig.query.all()
    
    return render_template('admin/dashboard.html', stats=stats, recent_news=recent_news, recent_users=recent_users, api_configs=api_configs)

# ===== BERITA =====
@admin_bp.route('/berita')
def news_list():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    
    query = News.query
    if status:
        query = query.filter_by(status=status)
    
    news = query.order_by(News.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    categories = NewsCategory.query.all()
    
    return render_template('admin/news/list.html', news=news, categories=categories, current_status=status)

@admin_bp.route('/berita/tambah', methods=['GET', 'POST'])
def news_create():
    form = NewsForm()
    form.category_id.choices = [(0, '-- Pilih Kategori --')] + [(c.id, c.name) for c in NewsCategory.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        news = News(
            title=form.title.data,
            excerpt=form.excerpt.data,
            content=sanitize_html(form.content.data),
            category_id=form.category_id.data if form.category_id.data else None,
            author_id=current_user.id,
            status=form.status.data,
            is_featured=form.is_featured.data,
            is_breaking=form.is_breaking.data,
            is_trending=form.is_trending.data,
            meta_title=form.meta_title.data,
            meta_description=form.meta_description.data,
            meta_keywords=form.meta_keywords.data,
            source='manual'
        )
        news.slug = news.generate_slug()
        
        if form.status.data == 'published':
            news.published_at = datetime.utcnow()
        
        if form.thumbnail.data and hasattr(form.thumbnail.data, 'filename') and form.thumbnail.data.filename:
            filename = save_image(form.thumbnail.data, folder='news')
            if filename:
                news.thumbnail = filename
        elif form.thumbnail_url.data:
            news.thumbnail = form.thumbnail_url.data
        
        db.session.add(news)
        db.session.commit()
        
        flash('Berita berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.news_list'))
    
    return render_template('admin/news/form.html', form=form, title='Tambah Berita')

@admin_bp.route('/berita/<int:id>/edit', methods=['GET', 'POST'])
def news_edit(id):
    news = News.query.get_or_404(id)
    form = NewsForm(obj=news)
    form.category_id.choices = [(0, '-- Pilih Kategori --')] + [(c.id, c.name) for c in NewsCategory.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        news.title = form.title.data
        news.excerpt = form.excerpt.data
        news.content = sanitize_html(form.content.data)
        news.category_id = form.category_id.data if form.category_id.data else None
        news.status = form.status.data
        news.is_featured = form.is_featured.data
        news.is_breaking = form.is_breaking.data
        news.is_trending = form.is_trending.data
        news.meta_title = form.meta_title.data
        news.meta_description = form.meta_description.data
        news.meta_keywords = form.meta_keywords.data
        
        if form.status.data == 'published' and not news.published_at:
            news.published_at = datetime.utcnow()
        
        if form.thumbnail.data and hasattr(form.thumbnail.data, 'filename') and form.thumbnail.data.filename:
            filename = save_image(form.thumbnail.data, folder='news')
            if filename:
                news.thumbnail = filename
        elif form.thumbnail_url.data:
            news.thumbnail = form.thumbnail_url.data
        
        db.session.commit()
        flash('Berita berhasil diperbarui!', 'success')
        return redirect(url_for('admin.news_list'))
    
    return render_template('admin/news/form.html', form=form, news=news, title='Edit Berita')

@admin_bp.route('/berita/<int:id>/hapus', methods=['POST'])
def news_delete(id):
    news = News.query.get_or_404(id)
    db.session.delete(news)
    db.session.commit()
    flash('Berita berhasil dihapus.', 'success')
    return redirect(url_for('admin.news_list'))

@admin_bp.route('/berita/fetch-api', methods=['POST'])
def news_fetch_api():
    news_items = NewsService.get_cryptopanic_news(filter_type='hot', limit=10)
    saved = 0
    for item in news_items:
        if NewsService.create_news_from_api(item):
            saved += 1
    flash(f'{saved} berita berhasil diambil dari API.', 'success')
    return redirect(url_for('admin.news_list'))

# ===== KATEGORI BERITA =====
@admin_bp.route('/kategori-berita')
def news_categories():
    categories = NewsCategory.query.order_by(NewsCategory.order).all()
    return render_template('admin/news/categories.html', categories=categories)

@admin_bp.route('/kategori-berita/tambah', methods=['GET', 'POST'])
def news_category_create():
    form = CategoryForm()
    if form.validate_on_submit():
        from slugify import slugify
        category = NewsCategory(
            name=form.name.data,
            slug=slugify(form.name.data),
            description=form.description.data,
            icon=form.icon.data or 'fas fa-newspaper',
            color=form.color.data or '#3b82f6',
            is_active=form.is_active.data
        )
        db.session.add(category)
        db.session.commit()
        flash('Kategori berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.news_categories'))
    return render_template('admin/news/category_form.html', form=form, title='Tambah Kategori')

@admin_bp.route('/kategori-berita/<int:id>/edit', methods=['GET', 'POST'])
def news_category_edit(id):
    category = NewsCategory.query.get_or_404(id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        from slugify import slugify
        category.name = form.name.data
        category.slug = slugify(form.name.data)
        category.description = form.description.data
        category.icon = form.icon.data
        category.color = form.color.data
        category.is_active = form.is_active.data
        db.session.commit()
        flash('Kategori berhasil diperbarui!', 'success')
        return redirect(url_for('admin.news_categories'))
    return render_template('admin/news/category_form.html', form=form, category=category, title='Edit Kategori')

@admin_bp.route('/kategori-berita/<int:id>/hapus', methods=['POST'])
def news_category_delete(id):
    category = NewsCategory.query.get_or_404(id)
    db.session.delete(category)
    db.session.commit()
    flash('Kategori berhasil dihapus.', 'success')
    return redirect(url_for('admin.news_categories'))

# ===== PENGGUNA =====
@admin_bp.route('/pengguna')
def users_list():
    page = request.args.get('page', 1, type=int)
    role = request.args.get('role', '')
    query = User.query
    if role:
        query = query.filter_by(role=role)
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/users/list.html', users=users, current_role=role)

@admin_bp.route('/pengguna/<int:id>')
def user_detail(id):
    user = User.query.get_or_404(id)
    return render_template('admin/users/detail.html', user=user)

@admin_bp.route('/pengguna/<int:id>/ubah-role', methods=['POST'])
def user_change_role(id):
    user = User.query.get_or_404(id)
    new_role = request.form.get('role')
    if new_role in ['user', 'moderator', 'admin']:
        user.role = new_role
        db.session.commit()
        flash(f'Role berhasil diubah.', 'success')
    return redirect(url_for('admin.user_detail', id=id))

@admin_bp.route('/pengguna/<int:id>/toggle-status', methods=['POST'])
def user_toggle_status(id):
    user = User.query.get_or_404(id)
    user.is_active = not user.is_active
    db.session.commit()
    flash('Status pengguna berhasil diubah.', 'success')
    return redirect(url_for('admin.user_detail', id=id))

@admin_bp.route('/pengguna/<int:id>/hapus', methods=['POST'])
def user_delete(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('Tidak dapat menghapus akun sendiri.', 'danger')
        return redirect(url_for('admin.users_list'))
    db.session.delete(user)
    db.session.commit()
    flash('Pengguna berhasil dihapus.', 'success')
    return redirect(url_for('admin.users_list'))

# ===== FORUM =====
@admin_bp.route('/forum')
def forum_list():
    page = request.args.get('page', 1, type=int)
    posts = ForumPost.query.order_by(ForumPost.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/forum/list.html', posts=posts)

@admin_bp.route('/forum/<int:id>/toggle', methods=['POST'])
def forum_toggle(id):
    post = ForumPost.query.get_or_404(id)
    post.is_active = not post.is_active
    db.session.commit()
    flash('Status diskusi berhasil diubah.', 'success')
    return redirect(url_for('admin.forum_list'))

@admin_bp.route('/forum/<int:id>/pin', methods=['POST'])
def forum_pin(id):
    post = ForumPost.query.get_or_404(id)
    post.is_pinned = not post.is_pinned
    db.session.commit()
    flash('Diskusi berhasil di-pin/unpin.', 'success')
    return redirect(url_for('admin.forum_list'))

@admin_bp.route('/forum/<int:id>/lock', methods=['POST'])
def forum_lock(id):
    post = ForumPost.query.get_or_404(id)
    post.is_locked = not post.is_locked
    db.session.commit()
    flash('Diskusi berhasil dikunci/dibuka.', 'success')
    return redirect(url_for('admin.forum_list'))

@admin_bp.route('/forum/<int:id>/hapus', methods=['POST'])
def forum_delete(id):
    post = ForumPost.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    flash('Diskusi berhasil dihapus.', 'success')
    return redirect(url_for('admin.forum_list'))

@admin_bp.route('/forum/kategori')
def forum_categories():
    categories = ForumCategory.query.order_by(ForumCategory.order).all()
    return render_template('admin/forum/categories.html', categories=categories)

@admin_bp.route('/forum/kategori/tambah', methods=['GET', 'POST'])
def forum_category_create():
    form = ForumCategoryForm()
    if form.validate_on_submit():
        from slugify import slugify
        category = ForumCategory(
            name=form.name.data,
            slug=slugify(form.name.data),
            description=form.description.data,
            icon=form.icon.data or 'fas fa-comments',
            color=form.color.data or '#10b981',
            is_active=form.is_active.data
        )
        db.session.add(category)
        db.session.commit()
        flash('Kategori forum berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.forum_categories'))
    return render_template('admin/forum/category_form.html', form=form, title='Tambah Kategori Forum')

# ===== BANNER/SLIDER =====
@admin_bp.route('/banner')
def banner_list():
    banners = Banner.query.order_by(Banner.order).all()
    return render_template('admin/banners/list.html', banners=banners)

@admin_bp.route('/banner/tambah', methods=['GET', 'POST'])
def banner_create():
    form = BannerForm()
    if form.validate_on_submit():
        banner = Banner(
            title=form.title.data,
            subtitle=form.subtitle.data,
            image_url=form.image_url.data,
            link_url=form.link_url.data,
            link_text=form.link_text.data,
            order=form.order.data,
            is_active=form.is_active.data
        )
        db.session.add(banner)
        db.session.commit()
        flash('Banner berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.banner_list'))
    return render_template('admin/banners/form.html', form=form, title='Tambah Banner')

@admin_bp.route('/banner/<int:id>/edit', methods=['GET', 'POST'])
def banner_edit(id):
    banner = Banner.query.get_or_404(id)
    form = BannerForm(obj=banner)
    if form.validate_on_submit():
        banner.title = form.title.data
        banner.subtitle = form.subtitle.data
        banner.image_url = form.image_url.data
        banner.link_url = form.link_url.data
        banner.link_text = form.link_text.data
        banner.order = form.order.data
        banner.is_active = form.is_active.data
        db.session.commit()
        flash('Banner berhasil diperbarui!', 'success')
        return redirect(url_for('admin.banner_list'))
    return render_template('admin/banners/form.html', form=form, banner=banner, title='Edit Banner')

@admin_bp.route('/banner/<int:id>/hapus', methods=['POST'])
def banner_delete(id):
    banner = Banner.query.get_or_404(id)
    db.session.delete(banner)
    db.session.commit()
    flash('Banner berhasil dihapus.', 'success')
    return redirect(url_for('admin.banner_list'))

@admin_bp.route('/banner/<int:id>/toggle', methods=['POST'])
def banner_toggle(id):
    banner = Banner.query.get_or_404(id)
    banner.is_active = not banner.is_active
    db.session.commit()
    flash('Status banner berhasil diubah.', 'success')
    return redirect(url_for('admin.banner_list'))

# ===== IKLAN =====
@admin_bp.route('/iklan')
def ads_list():
    ads = Advertisement.query.order_by(Advertisement.created_at.desc()).all()
    return render_template('admin/ads/list.html', ads=ads)

@admin_bp.route('/iklan/tambah', methods=['GET', 'POST'])
def ads_create():
    form = AdvertisementForm()
    if form.validate_on_submit():
        ad = Advertisement(
            name=form.name.data,
            ad_type=form.ad_type.data,
            position=form.position.data,
            image_url=form.image_url.data,
            target_url=form.target_url.data,
            alt_text=form.alt_text.data,
            ad_slot=form.ad_slot.data,
            ad_format=form.ad_format.data,
            custom_code=form.custom_code.data,
            responsive=form.responsive.data,
            show_on_mobile=form.show_on_mobile.data,
            show_on_desktop=form.show_on_desktop.data,
            is_active=form.is_active.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data
        )
        db.session.add(ad)
        db.session.commit()
        flash('Iklan berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.ads_list'))
    return render_template('admin/ads/form.html', form=form, title='Tambah Iklan')

@admin_bp.route('/iklan/<int:id>/edit', methods=['GET', 'POST'])
def ads_edit(id):
    ad = Advertisement.query.get_or_404(id)
    form = AdvertisementForm(obj=ad)
    if form.validate_on_submit():
        ad.name = form.name.data
        ad.ad_type = form.ad_type.data
        ad.position = form.position.data
        ad.image_url = form.image_url.data
        ad.target_url = form.target_url.data
        ad.alt_text = form.alt_text.data
        ad.ad_slot = form.ad_slot.data
        ad.ad_format = form.ad_format.data
        ad.custom_code = form.custom_code.data
        ad.responsive = form.responsive.data
        ad.show_on_mobile = form.show_on_mobile.data
        ad.show_on_desktop = form.show_on_desktop.data
        ad.is_active = form.is_active.data
        ad.start_date = form.start_date.data
        ad.end_date = form.end_date.data
        db.session.commit()
        flash('Iklan berhasil diperbarui!', 'success')
        return redirect(url_for('admin.ads_list'))
    return render_template('admin/ads/form.html', form=form, ad=ad, title='Edit Iklan')

@admin_bp.route('/iklan/<int:id>/toggle', methods=['POST'])
def ads_toggle(id):
    ad = Advertisement.query.get_or_404(id)
    ad.is_active = not ad.is_active
    db.session.commit()
    flash('Status iklan berhasil diubah.', 'success')
    return redirect(url_for('admin.ads_list'))

@admin_bp.route('/iklan/<int:id>/hapus', methods=['POST'])
def ads_delete(id):
    ad = Advertisement.query.get_or_404(id)
    db.session.delete(ad)
    db.session.commit()
    flash('Iklan berhasil dihapus.', 'success')
    return redirect(url_for('admin.ads_list'))

# ===== PENGATURAN =====
@admin_bp.route('/pengaturan', methods=['GET', 'POST'])
def settings():
    settings = SiteSettings.get_settings()
    form = SiteSettingsForm(obj=settings)
    if form.validate_on_submit():
        settings.site_name = form.site_name.data
        settings.site_description = form.site_description.data
        settings.site_keywords = form.site_keywords.data
        settings.logo_url = form.logo_url.data
        settings.facebook_url = form.facebook_url.data
        settings.twitter_url = form.twitter_url.data
        settings.instagram_url = form.instagram_url.data
        settings.telegram_url = form.telegram_url.data
        settings.youtube_url = form.youtube_url.data
        settings.contact_email = form.contact_email.data
        settings.contact_phone = form.contact_phone.data
        settings.contact_address = form.contact_address.data
        settings.google_analytics_id = form.google_analytics_id.data
        settings.google_adsense_client = form.google_adsense_client.data
        settings.google_adsense_enabled = form.google_adsense_enabled.data
        settings.enable_forum = form.enable_forum.data
        settings.enable_comments = form.enable_comments.data
        settings.enable_registration = form.enable_registration.data
        settings.enable_chat = form.enable_chat.data
        settings.maintenance_mode = form.maintenance_mode.data
        db.session.commit()
        flash('Pengaturan berhasil disimpan!', 'success')
        return redirect(url_for('admin.settings'))
    return render_template('admin/settings/general.html', form=form, settings=settings)

# ===== API CONFIG =====
@admin_bp.route('/api-config')
def api_config_list():
    apis = APIConfig.query.all()
    return render_template('admin/settings/api_config.html', apis=apis)

@admin_bp.route('/api-config/<int:id>/edit', methods=['GET', 'POST'])
def api_config_edit(id):
    api = APIConfig.query.get_or_404(id)
    form = APIConfigForm(obj=api)
    if form.validate_on_submit():
        api.api_key = form.api_key.data
        api.api_secret = form.api_secret.data
        api.base_url = form.base_url.data
        api.is_active = form.is_active.data
        api.last_error = None
        db.session.commit()
        flash('Konfigurasi API berhasil diperbarui!', 'success')
        return redirect(url_for('admin.api_config_list'))
    return render_template('admin/settings/api_form.html', form=form, api=api)

@admin_bp.route('/api-config/<int:id>/test', methods=['POST'])
def api_config_test(id):
    api = APIConfig.query.get_or_404(id)
    try:
        import requests
        if api.name == 'coingecko':
            response = requests.get(f"{api.base_url}/ping", timeout=10)
            response.raise_for_status()
            api.log_success()
            flash('Koneksi CoinGecko API berhasil!', 'success')
        elif api.name == 'cryptopanic':
            if not api.api_key:
                flash('API Key belum diisi.', 'warning')
            else:
                response = requests.get(f"{api.base_url}/posts/", params={'auth_token': api.api_key, 'public': 'true'}, timeout=10)
                response.raise_for_status()
                api.log_success()
                flash('Koneksi CryptoPanic API berhasil!', 'success')
    except Exception as e:
        api.log_error(str(e))
        flash(f'Koneksi gagal: {str(e)}', 'danger')
    return redirect(url_for('admin.api_config_list'))

# ===== MENU =====
@admin_bp.route('/menu')
def menu_list():
    menus = Menu.query.filter_by(parent_id=None).order_by(Menu.position, Menu.order).all()
    return render_template('admin/settings/menu.html', menus=menus)

@admin_bp.route('/menu/tambah', methods=['GET', 'POST'])
def menu_create():
    form = MenuForm()
    if form.validate_on_submit():
        menu = Menu(
            name=form.name.data,
            url=form.url.data,
            icon=form.icon.data,
            target=form.target.data,
            position=form.position.data,
            order=form.order.data,
            is_active=form.is_active.data
        )
        db.session.add(menu)
        db.session.commit()
        flash('Menu berhasil ditambahkan!', 'success')
        return redirect(url_for('admin.menu_list'))
    return render_template('admin/settings/menu_form.html', form=form, title='Tambah Menu')

@admin_bp.route('/menu/<int:id>/hapus', methods=['POST'])
def menu_delete(id):
    menu = Menu.query.get_or_404(id)
    db.session.delete(menu)
    db.session.commit()
    flash('Menu berhasil dihapus.', 'success')
    return redirect(url_for('admin.menu_list'))

# ===== CLEAR CACHE =====
@admin_bp.route('/clear-cache', methods=['POST'])
def clear_cache():
    from app.services.crypto_service import CryptoService
    from app.services.news_service import NewsService
    CryptoService.CACHE = {}
    NewsService.CACHE = {}
    flash('Cache berhasil dibersihkan!', 'success')
    return redirect(url_for('admin.dashboard'))
