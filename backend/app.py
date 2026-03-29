from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
import os

# Blueprints
from routes.routes import auth_bp
from routes.verify_routes import verify_bp   # <-- NEW

UPLOAD_FOLDER = "uploads"

# ---------------------------
# CREATE FLASK APP
# ---------------------------
app = Flask(__name__)
app.secret_key = "supersecret123"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

CORS(app)

# ---------------------------
# REGISTER BLUEPRINTS
# ---------------------------
app.register_blueprint(auth_bp)
app.register_blueprint(verify_bp)     # <-- NEW verification module

# ---------------------------
# HOME PAGE
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------------------
# SERVE UPLOADED FILES
# ---------------------------
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# ---------------------------
# START SERVER
# ---------------------------
if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
