from flask import Blueprint, jsonify, request
from app import db
from app.models.news import News, NewsCategory
from app.models.forum import ForumPost
from app.models.settings import Advertisement
from app.services.news_service import NewsService
from app.services.crypto_service import CryptoService

api_bp = Blueprint('api', __name__)

@api_bp.route('/crypto/prices')
def get_crypto_prices():
    limit = request.args.get('limit', 10, type=int)
    currency = request.args.get('currency', 'idr')
    coins = CryptoService.get_top_coins(limit=limit, currency=currency)
    return jsonify({'success': True, 'data': coins})

@api_bp.route('/crypto/trending')
def get_trending_crypto():
    trending = CryptoService.get_trending_coins()
    return jsonify({'success': True, 'data': trending})

@api_bp.route('/crypto/global')
def get_global_stats():
    stats = CryptoService.get_global_stats()
    return jsonify({'success': True, 'data': stats})

@api_bp.route('/crypto/fear-greed')
def get_fear_greed():
    index = CryptoService.get_fear_greed_index()
    return jsonify({'success': True, 'data': index})

@api_bp.route('/crypto/<coin_id>')
def get_coin_detail(coin_id):
    coin = CryptoService.get_coin_detail(coin_id)
    if not coin:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    return jsonify({'success': True, 'data': coin})

@api_bp.route('/crypto/<coin_id>/chart')
def get_coin_chart(coin_id):
    days = request.args.get('days', 7, type=int)
    currency = request.args.get('currency', 'idr')
    chart = CryptoService.get_coin_chart(coin_id, days=days, currency=currency)
    return jsonify({'success': True, 'data': chart})

@api_bp.route('/crypto/search')
def search_crypto():
    query = request.args.get('q', '')
    if not query:
        return jsonify({'success': False, 'error': 'Query required'}), 400
    results = CryptoService.search_coins(query)
    return jsonify({'success': True, 'data': results})

@api_bp.route('/news')
def get_news():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    news = News.query.filter_by(status='published').order_by(News.published_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': [n.to_dict() for n in news.items],
        'pagination': {'page': news.page, 'pages': news.pages, 'total': news.total}
    })

@api_bp.route('/news/api-feed')
def get_api_news():
    filter_type = request.args.get('filter', 'hot')
    limit = request.args.get('limit', 20, type=int)
    news = NewsService.get_cryptopanic_news(filter_type=filter_type, limit=limit)
    return jsonify({'success': True, 'data': news})

@api_bp.route('/ads/<int:ad_id>/click', methods=['POST'])
def track_ad_click(ad_id):
    ad = Advertisement.query.get(ad_id)
    if ad:
        ad.increment_click()
    return jsonify({'success': True})
