from app import db
from datetime import datetime
from slugify import slugify
import re

class NewsCategory(db.Model):
    """Kategori berita"""
    __tablename__ = 'news_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50), default='fas fa-newspaper')
    color = db.Column(db.String(20), default='#3b82f6')
    is_active = db.Column(db.Boolean, default=True)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    news = db.relationship('News', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<NewsCategory {self.name}>'


class News(db.Model):
    """Model untuk berita"""
    __tablename__ = 'news'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False, index=True)
    excerpt = db.Column(db.Text)
    content = db.Column(db.Text, nullable=False)
    thumbnail = db.Column(db.String(255))
    
    # Meta
    source = db.Column(db.String(100), default='manual')  # manual, api, rss
    source_url = db.Column(db.String(500))
    
    # Status
    status = db.Column(db.String(20), default='draft')  # draft, published, archived
    is_featured = db.Column(db.Boolean, default=False)
    is_breaking = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    
    # Statistics
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    shares = db.Column(db.Integer, default=0)
    
    # SEO
    meta_title = db.Column(db.String(160))
    meta_description = db.Column(db.String(300))
    meta_keywords = db.Column(db.String(255))
    
    # Relationships
    category_id = db.Column(db.Integer, db.ForeignKey('news_categories.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    published_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def generate_slug(self):
        base_slug = slugify(self.title, max_length=200)
        slug = base_slug
        counter = 1
        while News.query.filter_by(slug=slug).first() is not None:
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug
    
    def increment_views(self):
        self.views += 1
        db.session.commit()
    
    def get_reading_time(self):
        word_count = len(re.findall(r'\w+', self.content))
        return max(1, round(word_count / 200))
    
    def get_thumbnail_url(self):
        if self.thumbnail:
            if self.thumbnail.startswith('http'):
                return self.thumbnail
            return f'/static/uploads/news/{self.thumbnail}'
        return '/static/images/default-news.jpg'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'excerpt': self.excerpt,
            'thumbnail': self.get_thumbnail_url(),
            'category': self.category.name if self.category else None,
            'author': self.author.username if self.author else 'Admin',
            'views': self.views,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'reading_time': self.get_reading_time(),
        }
    
    def __repr__(self):
        return f'<News {self.title[:50]}>'
