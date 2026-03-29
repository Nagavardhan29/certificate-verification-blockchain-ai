# routes/verify_routes.py
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
from ml.verify_engine import verify_certificate

verify_bp = Blueprint('verify', __name__)
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@verify_bp.route('/verify-certificate', methods=['POST'])
def verify_certificate_route():
    """
    Verifier uploads an image/pdf of certificate to be checked.
    Response contains OCR metadata, verdict, matched record/block (if any).
    """
    if "certificateFile" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["certificateFile"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    file.save(save_path)

    # Run verification pipeline
    try:
        res = verify_certificate(save_path)
        # Optionally remove the saved file after processing (comment out if you want to keep uploads)
        # os.remove(save_path)
        return jsonify(res), 200
    except Exception as e:
        current_app.logger.exception("Error in verification pipeline")
        return jsonify({"error": "Verification failed", "details": str(e)}), 500
