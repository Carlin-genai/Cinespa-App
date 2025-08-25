from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Form(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255))
    description = db.Column(db.Text)
    fields = db.Column(db.Text)  # JSON string
    logo_url = db.Column(db.String(512))
    background_image = db.Column(db.String(512))
    theme_color = db.Column(db.String(64))
    font_style = db.Column(db.String(64))
    design_theme = db.Column(db.String(64))  # e.g., “Modern”, “Minimal”, etc.
