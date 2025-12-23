from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField
from wtforms.validators import DataRequired, Length, Optional

class PostForm(FlaskForm):
    title = StringField('Judul', validators=[DataRequired(), Length(min=5, max=255)])
    content = TextAreaField('Konten', validators=[DataRequired(), Length(min=20)])
    category_id = SelectField('Kategori', coerce=int, validators=[DataRequired()])

class CommentForm(FlaskForm):
    content = TextAreaField('Komentar', validators=[DataRequired(), Length(min=3, max=5000)])

class ForumCategoryForm(FlaskForm):
    name = StringField('Nama', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Deskripsi', validators=[Optional(), Length(max=500)])
    icon = StringField('Icon', validators=[Optional()])
    color = StringField('Warna', validators=[Optional()])
    is_active = BooleanField('Aktif', default=True)
