from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, BooleanField
from wtforms.validators import DataRequired, Length, Optional, URL

class NewsForm(FlaskForm):
    """Form berita"""
    title = StringField('Judul Berita', validators=[
        DataRequired(message='Judul wajib diisi'),
        Length(min=10, max=255, message='Judul harus 10-255 karakter')
    ])
    excerpt = TextAreaField('Ringkasan', validators=[
        Optional(),
        Length(max=500, message='Ringkasan maksimal 500 karakter')
    ])
    content = TextAreaField('Konten', validators=[
        DataRequired(message='Konten wajib diisi'),
        Length(min=50, message='Konten minimal 50 karakter')
    ])
    category_id = SelectField('Kategori', coerce=int, validators=[
        DataRequired(message='Kategori wajib dipilih')
    ])
    thumbnail = FileField('Gambar Thumbnail', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Hanya file gambar yang diizinkan')
    ])
    thumbnail_url = StringField('URL Gambar (alternatif)', validators=[
        Optional(),
        URL(message='Format URL tidak valid')
    ])
    status = SelectField('Status', choices=[
        ('draft', 'Draft'),
        ('published', 'Terbit'),
        ('archived', 'Arsip')
    ], default='draft')
    is_featured = BooleanField('Berita Unggulan')
    is_breaking = BooleanField('Berita Terkini (Breaking)')
    is_trending = BooleanField('Berita Trending')
    meta_title = StringField('Meta Title (SEO)', validators=[
        Optional(),
        Length(max=160, message='Meta title maksimal 160 karakter')
    ])
    meta_description = TextAreaField('Meta Description (SEO)', validators=[
        Optional(),
        Length(max=300, message='Meta description maksimal 300 karakter')
    ])
    meta_keywords = StringField('Meta Keywords (SEO)', validators=[
        Optional(),
        Length(max=255, message='Keywords maksimal 255 karakter')
    ])

class CategoryForm(FlaskForm):
    """Form kategori berita"""
    name = StringField('Nama Kategori', validators=[
        DataRequired(message='Nama kategori wajib diisi'),
        Length(min=2, max=100, message='Nama harus 2-100 karakter')
    ])
    description = TextAreaField('Deskripsi', validators=[
        Optional(),
        Length(max=500, message='Deskripsi maksimal 500 karakter')
    ])
    icon = StringField('Icon (Font Awesome)', validators=[
        Optional(),
        Length(max=50, message='Icon maksimal 50 karakter')
    ])
    color = StringField('Warna (Hex)', validators=[
        Optional(),
        Length(max=20, message='Warna maksimal 20 karakter')
    ])
    is_active = BooleanField('Aktif', default=True)
