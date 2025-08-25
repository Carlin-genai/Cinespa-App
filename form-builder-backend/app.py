import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from models import db, Form
from ai_generator import generate_form_from_prompt

app = Flask(__name__)
CORS(app)

# Config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'svg'}

db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route("/")
def index():
    return {"message": "Smart Form Builder Backend is running ✅"}

@app.route("/upload_image", methods=["POST"])
def upload_image():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(path)
        return jsonify({"message": "File uploaded", "url": f"/uploads/{filename}"})
    else:
        return jsonify({"error": "Invalid file type"}), 400

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route("/create_form", methods=["POST"])
def create_form():
    data = request.json
    new_form = Form(
        title=data.get("title"),
        description=data.get("description"),
        fields=data.get("fields"),  # JSON string
        logo_url=data.get("logo_url"),
        background_image=data.get("background_image"),
        theme_color=data.get("theme_color"),
        font_style=data.get("font_style"),
        design_theme=data.get("design_theme")
    )
    db.session.add(new_form)
    db.session.commit()
    return jsonify({"message": "Form created", "form_id": new_form.id})

@app.route("/get_form/<int:form_id>", methods=["GET"])
def get_form(form_id):
    form = Form.query.get(form_id)
    if not form:
        return jsonify({"error": "Form not found"}), 404

    return jsonify({
        "id": form.id,
        "title": form.title,
        "description": form.description,
        "fields": form.fields,
        "logo_url": form.logo_url,
        "background_image": form.background_image,
        "theme_color": form.theme_color,
        "font_style": form.font_style,
        "design_theme": form.design_theme
    })

@app.route("/generate_form", methods=["POST"])
def generate_form():
    data = request.json
    prompt = data.get("prompt")
    result = generate_form_from_prompt(prompt)
    return jsonify(result)
