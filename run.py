#!/usr/bin/env python3
"""MarkasCoin - Portal Berita Cryptocurrency Indonesia"""

from app import create_app, db, socketio
from app.models import User, News, NewsCategory, ForumPost, ForumCategory, SiteSettings, APIConfig, Banner, Advertisement
import os

app = create_app(os.environ.get('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'News': News}

def init_database():
    """Inisialisasi database"""
    with app.app_context():
        db.create_all()
        
        # Admin default
        admin = User.query.filter_by(email='admin@markascoin.com').first()
        if not admin:
            admin = User(username='admin', email='admin@markascoin.com', full_name='Administrator', role='admin', is_verified=True)
            admin.set_password('admin123')
            db.session.add(admin)
        
        # Kategori berita
        categories = [
            {'name': 'Bitcoin', 'slug': 'bitcoin', 'icon': 'fab fa-bitcoin', 'color': '#f7931a'},
            {'name': 'Ethereum', 'slug': 'ethereum', 'icon': 'fab fa-ethereum', 'color': '#627eea'},
            {'name': 'Altcoin', 'slug': 'altcoin', 'icon': 'fas fa-coins', 'color': '#00d4aa'},
            {'name': 'DeFi', 'slug': 'defi', 'icon': 'fas fa-chart-line', 'color': '#8b5cf6'},
            {'name': 'NFT', 'slug': 'nft', 'icon': 'fas fa-image', 'color': '#ec4899'},
            {'name': 'Regulasi', 'slug': 'regulasi', 'icon': 'fas fa-gavel', 'color': '#ef4444'},
            {'name': 'Edukasi', 'slug': 'edukasi', 'icon': 'fas fa-graduation-cap', 'color': '#10b981'},
            {'name': 'Analisis', 'slug': 'analisis', 'icon': 'fas fa-chart-bar', 'color': '#3b82f6'},
        ]
        for cat in categories:
            if not NewsCategory.query.filter_by(slug=cat['slug']).first():
                db.session.add(NewsCategory(**cat))
        
        # Kategori forum
        forum_cats = [
            {'name': 'Diskusi Umum', 'slug': 'diskusi-umum', 'icon': 'fas fa-comments', 'color': '#3b82f6'},
            {'name': 'Trading', 'slug': 'trading', 'icon': 'fas fa-exchange-alt', 'color': '#10b981'},
            {'name': 'Teknikal Analisis', 'slug': 'teknikal-analisis', 'icon': 'fas fa-chart-line', 'color': '#8b5cf6'},
            {'name': 'Proyek Baru', 'slug': 'proyek-baru', 'icon': 'fas fa-rocket', 'color': '#f59e0b'},
        ]
        for cat in forum_cats:
            if not ForumCategory.query.filter_by(slug=cat['slug']).first():
                db.session.add(ForumCategory(**cat))
        
        # Settings
        if not SiteSettings.query.first():
            db.session.add(SiteSettings())
        
        # API Config
        api_configs = [
            {'name': 'cryptopanic', 'display_name': 'CryptoPanic', 'base_url': 'https://cryptopanic.com/api/v1'},
            {'name': 'coingecko', 'display_name': 'CoinGecko', 'base_url': 'https://api.coingecko.com/api/v3'},
        ]
        for api in api_configs:
            if not APIConfig.query.filter_by(name=api['name']).first():
                db.session.add(APIConfig(**api))
        
        # Banner default
        if not Banner.query.first():
            banners = [
                {'title': 'Selamat Datang di MarkasCoin', 'subtitle': 'Portal Berita Cryptocurrency Terpercaya di Indonesia', 'image_url': 'https://images.unsplash.com/photo-1639762681485-074b7f938ba0?w=1200', 'link_url': '/berita', 'link_text': 'Baca Berita', 'order': 1},
                {'title': 'Analisis Pasar Real-time', 'subtitle': 'Pantau harga crypto dan trending coins setiap saat', 'image_url': 'https://images.unsplash.com/photo-1642790106117-e829e14a795f?w=1200', 'link_url': '/analisis', 'link_text': 'Lihat Analisis', 'order': 2},
                {'title': 'Gabung Komunitas', 'subtitle': 'Diskusi dan berbagi informasi dengan sesama crypto enthusiast', 'image_url': 'https://images.unsplash.com/photo-1559526324-4b87b5e36e44?w=1200', 'link_url': '/forum', 'link_text': 'Ke Forum', 'order': 3},
            ]
            for b in banners:
                db.session.add(Banner(**b))
        
        # Berita contoh
        if not News.query.first():
            cat = NewsCategory.query.filter_by(slug='bitcoin').first()
            news = News(
                title='Bitcoin Mencapai Harga Tertinggi Sepanjang Masa',
                slug='bitcoin-mencapai-harga-tertinggi',
                excerpt='Harga Bitcoin terus menunjukkan tren positif dan mencapai level tertinggi baru.',
                content='<p>Bitcoin, cryptocurrency terbesar di dunia berdasarkan kapitalisasi pasar, telah mencapai harga tertinggi sepanjang masa. Para analis memprediksi tren bullish akan terus berlanjut seiring dengan meningkatnya adopsi institusional.</p><p>Beberapa faktor yang mendorong kenaikan harga termasuk approval ETF Bitcoin, halving yang akan datang, dan meningkatnya minat dari investor retail maupun institusional.</p>',
                category_id=cat.id if cat else None,
                author_id=admin.id,
                status='published',
                is_featured=True,
                published_at=db.func.now(),
                thumbnail='https://images.unsplash.com/photo-1518546305927-5a555bb7020d?w=800'
            )
            db.session.add(news)
        
        db.session.commit()
        print("✅ Database berhasil diinisialisasi!")

if __name__ == '__main__':
    init_database()
    print("\n🚀 MarkasCoin Server Running...")
    print("📍 URL: http://localhost:5000")
    print("👤 Admin: admin@markascoin.com / admin123\n")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
