# backend/ml/verify_engine.py

from typing import Dict, Any
from datetime import datetime
from ml.ocr_engine import ocr_extract_metadata
from blockchain.blockchain import certificate_hash_file, metadata_hash
from database.db import db


def normalize_date(date_str: str) -> str:
    if not date_str:
        return ""
    date_str = date_str.strip()
    for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y"):
        try:
            return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def verify_certificate(filepath: str) -> Dict[str, Any]:
    """
    STRICT RULE:
    REAL only if BOTH file hash and metadata hash match SAME blockchain record.
    Else FAKE.
    """

    result = {
        "verdict": "fake",
        "reason": "Certificate not found on blockchain.",
        "ocr_metadata": {},
        "file_hash": ""
    }

    # 1️⃣ OCR
    ocr_meta = ocr_extract_metadata(filepath)
    result["ocr_metadata"] = ocr_meta

    # 2️⃣ HASHES
    file_hash = certificate_hash_file(filepath)
    result["file_hash"] = file_hash

    normalized_issue_date = normalize_date(ocr_meta.get("issue_date", ""))

    # 3️⃣ CHECK AGAINST BLOCKCHAIN RECORDS
    for record in db["certificates"].find({}):
        expected_meta = {
            "student_name": ocr_meta.get("student_name", "").strip(),
            "registration_number": ocr_meta.get("registration_number", "").strip(),
            "certificate_si_no": ocr_meta.get("certificate_si_no", "").strip(),
            "issue_date": normalized_issue_date,
            "issuer": record.get("issuer", "")
        }

        if (
            record.get("file_hash") == file_hash and
            record.get("meta_hash") == metadata_hash(expected_meta)
        ):
            result.update({
                "verdict": "real",
                "reason": "Certificate verified successfully using blockchain."
            })
            return result

    return result
