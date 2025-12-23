import requests
from flask import current_app
from datetime import datetime
from slugify import slugify

class NewsService:
    """Service untuk mengambil dan mengelola berita crypto"""
    
    CACHE = {}
    CACHE_TIMEOUT = 300  # 5 minutes
    
    @staticmethod
    def _get_cached(key):
        if key in NewsService.CACHE:
            data, timestamp = NewsService.CACHE[key]
            if (datetime.now() - timestamp).seconds < NewsService.CACHE_TIMEOUT:
                return data
        return None
    
    @staticmethod
    def _set_cache(key, data):
        NewsService.CACHE[key] = (data, datetime.now())
    
    @staticmethod
    def get_cryptopanic_news(filter_type='hot', currencies=None, limit=20):
        """Ambil berita dari CryptoPanic API"""
        cache_key = f'cryptopanic_{filter_type}_{limit}'
        cached = NewsService._get_cached(cache_key)
        if cached:
            return cached
        
        try:
            from app.models.settings import APIConfig
            api_config = APIConfig.get_config('cryptopanic')
            api_key = api_config.api_key if api_config else ''
            
            if not api_key:
                return NewsService.get_fallback_news()
            
            url = "https://cryptopanic.com/api/v1/posts/"
            params = {
                'auth_token': api_key,
                'filter': filter_type,
                'public': 'true',
                'kind': 'news',
            }
            
            if currencies:
                params['currencies'] = currencies
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            news_items = data.get('results', [])[:limit]
            
            # Transform data
            translated_news = []
            for item in news_items:
                translated_item = {
                    'id': item.get('id'),
                    'title': item.get('title', ''),
                    'url': item.get('url'),
                    'source': item.get('source', {}).get('title', 'Unknown'),
                    'published_at': item.get('published_at'),
                    'currencies': [c.get('code') for c in item.get('currencies', [])],
                    'domain': item.get('domain'),
                }
                translated_news.append(translated_item)
            
            NewsService._set_cache(cache_key, translated_news)
            
            # Log success
            if api_config:
                api_config.log_success()
            
            return translated_news
            
        except Exception as e:
            print(f"CryptoPanic Error: {e}")
            try:
                from app.models.settings import APIConfig
                api_config = APIConfig.get_config('cryptopanic')
                if api_config:
                    api_config.log_error(str(e))
            except:
                pass
            return NewsService.get_fallback_news()
    
    @staticmethod
    def get_fallback_news():
        """Berita fallback dari database"""
        try:
            from app.models.news import News
            news = News.query.filter_by(status='published').order_by(News.published_at.desc()).limit(20).all()
            return [n.to_dict() for n in news]
        except:
            return []
    
    @staticmethod
    def create_news_from_api(news_data, category_slug='bitcoin'):
        """Simpan berita dari API ke database"""
        try:
            from app.models.news import News, NewsCategory
            from app import db
            
            # Cek apakah berita sudah ada
            source_url = news_data.get('url')
            if source_url:
                existing = News.query.filter_by(source_url=source_url).first()
                if existing:
                    return existing
            
            category = NewsCategory.query.filter_by(slug=category_slug).first()
            
            title = news_data.get('title', 'Untitled')
            
            news = News(
                title=title,
                excerpt=title,
                content=f"<p>{title}</p><p>Sumber: <a href='{source_url}' target='_blank'>{news_data.get('source', 'External')}</a></p>",
                source='api',
                source_url=source_url,
                status='published',
                category_id=category.id if category else None,
                published_at=datetime.utcnow()
            )
            news.slug = news.generate_slug()
            
            db.session.add(news)
            db.session.commit()
            
            return news
        except Exception as e:
            print(f"Error creating news: {e}")
            return None
    
    @staticmethod
    def search_news(query, page=1, per_page=12):
        """Cari berita berdasarkan keyword"""
        try:
            from app.models.news import News
            from app import db
            
            search_term = f'%{query}%'
            
            news = News.query.filter(
                News.status == 'published',
                db.or_(
                    News.title.ilike(search_term),
                    News.content.ilike(search_term),
                    News.excerpt.ilike(search_term)
                )
            ).order_by(News.published_at.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return news
        except Exception as e:
            print(f"Search error: {e}")
            return None
    
    @staticmethod
    def get_related_news(news_id, limit=5):
        """Ambil berita terkait"""
        try:
            from app.models.news import News
            
            news = News.query.get(news_id)
            if not news:
                return []
            
            related = News.query.filter(
                News.id != news_id,
                News.status == 'published',
                News.category_id == news.category_id
            ).order_by(News.published_at.desc()).limit(limit).all()
            
            return related
        except:
            return []
    
    @staticmethod
    def get_popular_news(days=7, limit=5):
        """Ambil berita populer berdasarkan views"""
        try:
            from app.models.news import News
            from datetime import timedelta
            
            since = datetime.utcnow() - timedelta(days=days)
            
            news = News.query.filter(
                News.status == 'published',
                News.published_at >= since
            ).order_by(News.views.desc()).limit(limit).all()
            
            return news
        except:
            return []
    
    @staticmethod
    def get_breaking_news():
        """Ambil berita breaking/urgent"""
        try:
            from app.models.news import News
            
            news = News.query.filter(
                News.status == 'published',
                News.is_breaking == True
            ).order_by(News.published_at.desc()).first()
            
            return news
        except:
            return None
    
    @staticmethod
    def get_featured_news(limit=5):
        """Ambil berita featured/unggulan"""
        try:
            from app.models.news import News
            
            news = News.query.filter(
                News.status == 'published',
                News.is_featured == True
            ).order_by(News.published_at.desc()).limit(limit).all()
            
            return news
        except:
            return []
