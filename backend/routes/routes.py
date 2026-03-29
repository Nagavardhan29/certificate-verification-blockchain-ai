# routes/routes.py
from flask import Blueprint, request, jsonify, render_template, session
from database.db import db
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os

from blockchain.blockchain import (
    certificate_hash_file,
    metadata_hash,
    chain
)

auth_bp = Blueprint('auth', __name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ===================== CERTIFICATE VERIFICATION =====================
""" @auth_bp.route("/verify-certificate", methods=["POST"])
def verify_certificate_route():
    if "certificateFile" not in request.files:
        return jsonify({"error": "No certificate file uploaded"}), 400

    file = request.files["certificateFile"]
    if file.filename == "":
        return jsonify({"error": "Empty file"}), 400

    filename = secure_filename(file.filename)
    verify_folder = "verify_uploads"
    os.makedirs(verify_folder, exist_ok=True)

    filepath = os.path.join(verify_folder, filename)
    file.save(filepath)

    try:
        from ml.verify_engine import verify_certificate
        result = verify_certificate(filepath)
        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            "error": "Verification failed",
            "details": str(e)
        }), 500 */"""


# ===================== HELPERS =====================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def normalize_date(date_str: str) -> str:
    """
    Normalize any date format to YYYY-MM-DD
    """
    if not date_str:
        return ""

    date_str = date_str.strip()

    for fmt in ("%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y"):
        try:
            return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return ""


# ===================== COLLECTIONS =====================

universities_collection = db["universities"]
verifiers_collection = db["verifiers"]
certificates_collection = db["certificates"]


# ===================== PAGE ROUTES =====================

@auth_bp.route("/university-home", methods=["GET"])
def university_home():
    return render_template("university_home.html")


@auth_bp.route("/university-register", methods=["GET"])
def university_register_page():
    return render_template("university_register.html")


@auth_bp.route("/university-login", methods=["GET"])
def university_login_page():
    return render_template("university_login.html")


@auth_bp.route("/verifier-register", methods=["GET"])
def verifier_register_page():
    return render_template("verifier_register.html")


@auth_bp.route("/verifier-login", methods=["GET"])
def verifier_login_page():
    return render_template("verifier_login.html")


@auth_bp.route("/verifier-home", methods=["GET"])
def verifier_home():
    return render_template("verifier_home.html")


# ===================== UNIVERSITY UPLOAD =====================

@auth_bp.route("/upload-certificate", methods=["POST"])
def upload_certificate():
    if "university_code" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    if "certificateFile" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["certificateFile"]

    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # ---------- FILE HASH ----------
    file_hash = certificate_hash_file(filepath)

    # ---------- DUPLICATE FILE CHECK ----------
    existing_file = certificates_collection.find_one({"file_hash": file_hash})
    if existing_file:
        return jsonify({
            "message": "⚠️ Certificate already exists on blockchain",
            "block_index": existing_file["block_index"]
        }), 200

    # ---------- METADATA ----------
    issue_date_raw = request.form.get("issued_date", "")
    issue_date = normalize_date(issue_date_raw)

    metadata = {
        "student_name": request.form.get("student_name", "").strip(),
        "registration_number": request.form.get("registration_number", "").strip(),
        "certificate_si_no": request.form.get("certificate_si_no", "").strip(),
        "issue_date": issue_date,
        "issuer": session["university_code"]
    }

    meta_hash = metadata_hash(metadata)

    # ---------- DUPLICATE METADATA CHECK ----------
    existing_meta = certificates_collection.find_one({"meta_hash": meta_hash})
    if existing_meta:
        return jsonify({
            "error": "🚨 Certificate with same details already exists"
        }), 400

    # ---------- BLOCKCHAIN ----------
    block = chain.add_transaction(file_hash)

    # ---------- STORE CERTIFICATE ----------
    certificates_collection.insert_one({
        "file_name": filename,
        "file_hash": file_hash,
        "meta_hash": meta_hash,
        "issuer": session["university_code"],
        "block_index": block["index"],
        "block_hash": block["hash"],
        "uploaded_at": datetime.utcnow()
    })

    return jsonify({
        "message": "✅ Certificate uploaded & anchored to blockchain",
        "file": filename,
        "block_index": block["index"]
    }), 201


# ===================== VIEW CERTIFICATES =====================

@auth_bp.route("/certificates", methods=["GET"])
def list_certificates():
    if "university_code" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    certs = list(
        certificates_collection.find(
            {"issuer": session["university_code"]},
            {"_id": 0}
        )
    )
    return jsonify(certs)


# ===================== AUTH APIs =====================

@auth_bp.route("/university-register", methods=["POST"])
def university_register():
    data = request.json

    if universities_collection.find_one({"university_code": data["university_code"]}):
        return jsonify({"error": "University already registered"}), 400

    universities_collection.insert_one({
        "university_name": data["university_name"],
        "university_code": data["university_code"],
        "password": generate_password_hash(data["password"])
    })

    return jsonify({"message": "University registered successfully"}), 201


@auth_bp.route("/university-login", methods=["POST"])
def university_login():
    data = request.json
    uni = universities_collection.find_one({"university_code": data["university_code"]})

    if uni and check_password_hash(uni["password"], data["password"]):
        session["university_code"] = uni["university_code"]
        return jsonify({
            "message": "Login successful",
            "redirect": "/university-home"
        }), 200

    return jsonify({"error": "Invalid credentials"}), 401


@auth_bp.route("/verifier-register", methods=["POST"])
def verifier_register():
    data = request.json

    if verifiers_collection.find_one({"email": data["email"]}):
        return jsonify({"error": "Verifier already exists"}), 400

    verifiers_collection.insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": generate_password_hash(data["password"])
    })

    return jsonify({"message": "Verifier registered successfully"}), 201


@auth_bp.route("/verifier-login", methods=["POST"])
def verifier_login():
    data = request.json
    verifier = verifiers_collection.find_one({"email": data["email"]})

    if verifier and check_password_hash(verifier["password"], data["password"]):
        return jsonify({
            "message": "Verifier login successful",
            "redirect": "/verifier-home"
        }), 200

    return jsonify({"error": "Invalid credentials"}), 401
