import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError, OperationalError

# 1. Cargar variables de entorno
load_dotenv()

# 2. Inicializar la extensión de base de datos (Global)
db = SQLAlchemy()

# 3. Configuración
class Config:
    DB_HOST = os.getenv("DB_HOST", "172.31.69.99")       
    DB_USER = os.getenv("DB_USER", "cloudcontacts_user")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "123456")
    DB_NAME = os.getenv("DB_NAME", "cloudcontacts_db")
    SECRET_KEY = os.getenv("SECRET_KEY", "super_secreto_cloudcontacts")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

# 4. Definición del Modelo (Tabla)
class Contact(db.Model):
    __tablename__ = 'contacts'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Contact {self.email}>'

# 5. Fábrica de la Aplicación
def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)

    # Inicializar la DB con la app configurada
    db.init_app(app)

    # Crear tablas automáticamente (Compatible con Flask 3.0+)
    with app.app_context():
        try:
            db.create_all()
            print("✅ Conexión a Base de Datos exitosa.")
        except OperationalError as e:
            app.logger.error("❌ Error conectando a la BD: %s", e)

    # Rutas
    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip().lower()
            phone = request.form.get("phone", "").strip()

            if not full_name or not email:
                flash("Nombre y correo son obligatorios.", "error")
                return redirect(url_for("index"))

            contact = Contact(full_name=full_name, email=email, phone=phone or None)

            try:
                db.session.add(contact)
                db.session.commit()
                flash("Contacto guardado correctamente.", "success")
                return redirect(url_for("contacts"))
            except IntegrityError:
                db.session.rollback()
                flash("El correo ya existe.", "error")
            except Exception as e:
                db.session.rollback()
                flash("Error al guardar.", "error")
                print(e)
            
            return redirect(url_for("index"))

        return render_template("index.html")

    @app.route("/contacts", methods=["GET"])
    def contacts():
        try:
            datos = Contact.query.order_by(Contact.created_at.desc()).all()
        except Exception:
            datos = []
            flash("Error al leer datos.", "error")
        return render_template("contacts.html", contacts=datos)

    return app

# 6. Punto de entrada
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)