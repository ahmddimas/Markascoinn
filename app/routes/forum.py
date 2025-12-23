from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user, login_required
from app import db, socketio
from app.models.forum import ForumPost, ForumComment, ForumCategory
from app.models.user import User
from app.forms.forum_forms import PostForm, CommentForm
from app.utils.helpers import sanitize_html, time_ago
from datetime import datetime

forum_bp = Blueprint('forum', __name__)

@forum_bp.route('/')
def index():
    categories = ForumCategory.query.filter_by(is_active=True).order_by(ForumCategory.order).all()
    latest_posts = ForumPost.query.filter_by(is_active=True).order_by(ForumPost.is_pinned.desc(), ForumPost.last_activity.desc()).limit(20).all()
    
    total_posts = ForumPost.query.filter_by(is_active=True).count()
    total_comments = ForumComment.query.filter_by(is_active=True).count()
    total_members = User.query.filter_by(is_active=True).count()
    
    return render_template('forum/index.html',
        categories=categories,
        latest_posts=latest_posts,
        total_posts=total_posts,
        total_comments=total_comments,
        total_members=total_members
    )

@forum_bp.route('/kategori/<slug>')
def category(slug):
    category = ForumCategory.query.filter_by(slug=slug, is_active=True).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    posts = ForumPost.query.filter_by(category_id=category.id, is_active=True).order_by(ForumPost.is_pinned.desc(), ForumPost.last_activity.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('forum/category.html', category=category, posts=posts)

@forum_bp.route('/diskusi/<slug>')
def post_detail(slug):
    post = ForumPost.query.filter_by(slug=slug, is_active=True).first_or_404()
    post.views += 1
    db.session.commit()
    
    page = request.args.get('page', 1, type=int)
    comments = ForumComment.query.filter_by(post_id=post.id, is_active=True, parent_id=None).order_by(ForumComment.created_at.asc()).paginate(page=page, per_page=20, error_out=False)
    
    form = CommentForm()
    
    return render_template('forum/post_detail.html', post=post, comments=comments, form=form)

@forum_bp.route('/buat-diskusi', methods=['GET', 'POST'])
@login_required
def create_post():
    form = PostForm()
    form.category_id.choices = [(c.id, c.name) for c in ForumCategory.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        post = ForumPost(
            title=form.title.data,
            content=sanitize_html(form.content.data),
            category_id=form.category_id.data,
            author_id=current_user.id
        )
        post.slug = post.generate_slug()
        
        db.session.add(post)
        db.session.commit()
        
        flash('Diskusi berhasil dibuat!', 'success')
        return redirect(url_for('forum.post_detail', slug=post.slug))
    
    return render_template('forum/create_post.html', form=form)

@forum_bp.route('/diskusi/<slug>/komentar', methods=['POST'])
@login_required
def add_comment(slug):
    post = ForumPost.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    if post.is_locked:
        flash('Diskusi ini telah dikunci.', 'warning')
        return redirect(url_for('forum.post_detail', slug=slug))
    
    form = CommentForm()
    
    if form.validate_on_submit():
        comment = ForumComment(
            content=sanitize_html(form.content.data),
            post_id=post.id,
            author_id=current_user.id
        )
        
        db.session.add(comment)
        post.last_activity = datetime.utcnow()
        db.session.commit()
        
        flash('Komentar berhasil ditambahkan.', 'success')
    
    return redirect(url_for('forum.post_detail', slug=slug))

@forum_bp.route('/diskusi/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    post = ForumPost.query.get_or_404(post_id)
    post.likes += 1
    db.session.commit()
    return jsonify({'likes': post.likes})

@forum_bp.route('/komentar/<int:comment_id>/like', methods=['POST'])
@login_required
def like_comment(comment_id):
    comment = ForumComment.query.get_or_404(comment_id)
    comment.likes += 1
    db.session.commit()
    return jsonify({'likes': comment.likes})

@forum_bp.route('/chat')
@login_required
def live_chat():
    return render_template('forum/chat.html')

@forum_bp.route('/api/online-users')
def get_online_users():
    return jsonify({'count': 0, 'users': []})

# SocketIO Events
@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        socketio.emit('user_joined', {'username': current_user.username, 'online_count': 1}, broadcast=True)

@socketio.on('send_message')
def handle_message(data):
    if current_user.is_authenticated:
        socketio.emit('room_message', {
            'type': 'chat',
            'username': current_user.username,
            'avatar': current_user.get_avatar_url(),
            'message': data.get('message', ''),
            'timestamp': datetime.utcnow().isoformat()
        }, broadcast=True)
