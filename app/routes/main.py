from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user, login_required
from app import db
from app.models.news import News, NewsCategory
from app.models.forum import ForumPost
from app.models.settings import SiteSettings, Advertisement, Banner
from app.services.news_service import NewsService
from app.services.crypto_service import CryptoService
from app.utils.helpers import format_datetime, time_ago, format_number, format_currency

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Halaman utama"""
    # Ambil berita terbaru
    latest_news = News.query.filter_by(status='published').order_by(News.published_at.desc()).limit(12).all()
    
    # Berita featured
    featured_news = News.query.filter_by(status='published', is_featured=True).order_by(News.published_at.desc()).limit(5).all()
    
    # Breaking news
    breaking_news = News.query.filter_by(status='published', is_breaking=True).order_by(News.published_at.desc()).first()
    
    # Berita populer
    popular_news = News.query.filter_by(status='published').order_by(News.views.desc()).limit(5).all()
    
    # Data crypto real-time
    top_coins = CryptoService.get_top_coins(limit=10)
    trending_coins = CryptoService.get_trending_coins()
    global_stats = CryptoService.get_global_stats()
    fear_greed = CryptoService.get_fear_greed_index()
    
    # Berita dari API
    api_news = NewsService.get_cryptopanic_news(filter_type='hot', limit=10)
    
    # Kategori
    categories = NewsCategory.query.filter_by(is_active=True).order_by(NewsCategory.order).all()
    
    # Diskusi terbaru
    latest_discussions = ForumPost.query.filter_by(is_active=True).order_by(ForumPost.last_activity.desc()).limit(5).all()
    
    # Iklan sidebar
    sidebar_ads = Advertisement.get_ads_by_position('sidebar_top')
    
    # Banners
    banners = Banner.get_active_banners()
    
    return render_template('main/index.html',
        latest_news=latest_news,
        featured_news=featured_news,
        breaking_news=breaking_news,
        popular_news=popular_news,
        top_coins=top_coins,
        trending_coins=trending_coins,
        global_stats=global_stats,
        fear_greed=fear_greed,
        api_news=api_news,
        categories=categories,
        latest_discussions=latest_discussions,
        sidebar_ads=sidebar_ads,
        banners=banners,
        is_home=True
    )

@main_bp.route('/berita')
def news_list():
    """Daftar berita"""
    page = request.args.get('page', 1, type=int)
    category_slug = request.args.get('kategori')
    
    query = News.query.filter_by(status='published')
    current_category = None
    
    if category_slug:
        category = NewsCategory.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
            current_category = category
    
    news = query.order_by(News.published_at.desc()).paginate(page=page, per_page=12, error_out=False)
    categories = NewsCategory.query.filter_by(is_active=True).all()
    popular_news = News.query.filter_by(status='published').order_by(News.views.desc()).limit(5).all()
    
    return render_template('main/news_list.html',
        news=news,
        categories=categories,
        current_category=current_category,
        popular_news=popular_news
    )

@main_bp.route('/berita/<slug>')
def news_detail(slug):
    """Detail berita"""
    news = News.query.filter_by(slug=slug, status='published').first_or_404()
    news.views += 1
    db.session.commit()
    
    related_news = NewsService.get_related_news(news.id, limit=5)
    popular_news = NewsService.get_popular_news(days=7, limit=5)
    top_coins = CryptoService.get_top_coins(limit=5)
    categories = NewsCategory.query.filter_by(is_active=True).all()
    sidebar_ads = Advertisement.get_ads_by_position('sidebar_top')
    
    return render_template('main/news_detail.html',
        news=news,
        related_news=related_news,
        popular_news=popular_news,
        top_coins=top_coins,
        categories=categories,
        sidebar_ads=sidebar_ads
    )

@main_bp.route('/cari')
def search():
    """Pencarian berita"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    
    if not query:
        return redirect(url_for('main.news_list'))
    
    results = NewsService.search_news(query, page=page, per_page=12)
    
    return render_template('main/search.html', query=query, results=results)

@main_bp.route('/kategori/<slug>')
def category_news(slug):
    """Berita berdasarkan kategori"""
    category = NewsCategory.query.filter_by(slug=slug, is_active=True).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    news = News.query.filter_by(category_id=category.id, status='published').order_by(News.published_at.desc()).paginate(page=page, per_page=12, error_out=False)
    categories = NewsCategory.query.filter_by(is_active=True).all()
    popular_news = News.query.filter_by(status='published').order_by(News.views.desc()).limit(5).all()
    
    return render_template('main/category.html',
        category=category,
        news=news,
        categories=categories,
        popular_news=popular_news
    )

@main_bp.route('/analisis')
def analysis():
    """Halaman analisis crypto"""
    top_coins = CryptoService.get_top_coins(limit=20)
    global_stats = CryptoService.get_global_stats()
    fear_greed = CryptoService.get_fear_greed_index()
    trending = CryptoService.get_trending_coins()
    
    analysis_category = NewsCategory.query.filter_by(slug='analisis').first()
    analysis_news = []
    if analysis_category:
        analysis_news = News.query.filter_by(category_id=analysis_category.id, status='published').order_by(News.published_at.desc()).limit(10).all()
    
    return render_template('main/analysis.html',
        top_coins=top_coins,
        global_stats=global_stats,
        fear_greed=fear_greed,
        trending=trending,
        analysis_news=analysis_news
    )

@main_bp.route('/coin/<coin_id>')
def coin_detail(coin_id):
    """Detail cryptocurrency"""
    coin = CryptoService.get_coin_detail(coin_id)
    if not coin:
        flash('Cryptocurrency tidak ditemukan.', 'warning')
        return redirect(url_for('main.analysis'))
    
    chart_data = CryptoService.get_coin_chart(coin_id, days=30)
    related_news = News.query.filter(News.status == 'published', News.title.ilike(f'%{coin_id}%')).order_by(News.published_at.desc()).limit(5).all()
    
    return render_template('main/coin_detail.html', coin=coin, chart_data=chart_data, related_news=related_news)

@main_bp.route('/tentang')
def about():
    """Halaman tentang"""
    settings = SiteSettings.get_settings()
    return render_template('main/about.html', settings=settings)

@main_bp.route('/kontak')
def contact():
    """Halaman kontak"""
    settings = SiteSettings.get_settings()
    return render_template('main/contact.html', settings=settings)

# Context processor untuk template
@main_bp.app_context_processor
def utility_processor():
    def get_ads(position):
        return Advertisement.get_ads_by_position(position)
    
    return {
        'format_datetime': format_datetime,
        'time_ago': time_ago,
        'format_number': format_number,
        'format_currency': format_currency,
        'get_ads': get_ads,
    }
