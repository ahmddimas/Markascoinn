from app import db
from datetime import datetime
from slugify import slugify

class ForumCategory(db.Model):
    """Kategori forum"""
    __tablename__ = 'forum_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50), default='fas fa-comments')
    color = db.Column(db.String(20), default='#10b981')
    is_active = db.Column(db.Boolean, default=True)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    posts = db.relationship('ForumPost', backref='category', lazy='dynamic')
    
    def get_post_count(self):
        return self.posts.filter_by(is_active=True).count()
    
    def __repr__(self):
        return f'<ForumCategory {self.name}>'


class ForumPost(db.Model):
    """Post forum/diskusi"""
    __tablename__ = 'forum_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_pinned = db.Column(db.Boolean, default=False)
    is_locked = db.Column(db.Boolean, default=False)
    
    # Statistics
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    
    # Relationships
    category_id = db.Column(db.Integer, db.ForeignKey('forum_categories.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    
    comments = db.relationship('ForumComment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    
    def generate_slug(self):
        base_slug = slugify(self.title, max_length=200)
        slug = base_slug
        counter = 1
        while ForumPost.query.filter_by(slug=slug).first() is not None:
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug
    
    def get_comment_count(self):
        return self.comments.filter_by(is_active=True).count()
    
    def increment_views(self):
        self.views += 1
        db.session.commit()
    
    def update_activity(self):
        self.last_activity = datetime.utcnow()
        db.session.commit()
    
    def __repr__(self):
        return f'<ForumPost {self.title[:50]}>'


class ForumComment(db.Model):
    """Komentar pada post forum"""
    __tablename__ = 'forum_comments'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_solution = db.Column(db.Boolean, default=False)
    
    # Statistics
    likes = db.Column(db.Integer, default=0)
    
    # Relationships
    post_id = db.Column(db.Integer, db.ForeignKey('forum_posts.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    parent_id = db.Column(db.Integer, db.ForeignKey('forum_comments.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Self-referential relationship untuk reply
    replies = db.relationship('ForumComment', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    
    def __repr__(self):
        return f'<ForumComment {self.id}>'
