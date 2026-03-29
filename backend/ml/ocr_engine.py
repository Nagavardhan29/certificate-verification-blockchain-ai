# backend/ml/ocr_engine.py

import re
import easyocr
from typing import Dict, List

# ===================== OCR READER =====================

reader = None

def get_reader(lang_list=["en"]):
    global reader
    if reader is None:
        reader = easyocr.Reader(lang_list, gpu=False)
    return reader


# ===================== OCR CORE =====================

def extract_lines_from_image(filepath: str) -> List[str]:
    r = get_reader()
    result = r.readtext(filepath, detail=0)
    return [line.strip() for line in result if line.strip()]


# ===================== DATE EXTRACTION =====================

def find_date(lines: List[str]) -> str:
    date_patterns = [
        r"\b\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}\b",
        r"\b\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2}\b",
        r"\b\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
        r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[ .,-]*\d{1,2}[, ]*\d{4}\b"
    ]

    for ln in lines:
        for pat in date_patterns:
            m = re.search(pat, ln, flags=re.IGNORECASE)
            if m:
                return m.group(0)
    return ""


# ===================== METADATA PARSER =====================

def parse_metadata(lines: List[str]) -> Dict[str, str]:

    metadata = {
        "student_name": "",
        "registration_number": "",
        "certificate_si_no": "",   # Serial No OR DOB
        "issue_date": ""
    }

    # -------- LABELS --------

    name_labels = [
        "Student Name",
        "This is to certify that",
        "Certified that"
    ]

    reg_labels = [
        "Registration No",
        "Registration Number",
        "Roll No",
        "Roll Number",
        "Roll.No"
    ]

    serial_labels = [
        "SI.NO",
        "SI No",
        "Serial No",
        "Serial Number",
        "Certificate No"
    ]

    dob_labels = [
        "Date of Birth",
        "DOB",
        "D.O.B"
    ]

    issue_date_labels = [
        "Date of Issue",
        "Issued on",
        "Issue Date",
        "Issued Date",
        "DATE"
    ]

    # -------- PARSING --------

    for i, ln in enumerate(lines):
        low = ln.lower()

        # ---- NAME ----
        for lab in name_labels:
            if lab.lower() in low and not metadata["student_name"]:
                if ":" in ln:
                    metadata["student_name"] = ln.split(":", 1)[1].strip()
                elif i + 1 < len(lines):
                    metadata["student_name"] = lines[i + 1].strip()

        # ---- REG / ROLL ----
        for lab in reg_labels:
            if lab.lower() in low and not metadata["registration_number"]:
                if ":" in ln:
                    metadata["registration_number"] = ln.split(":", 1)[1].strip()
                elif i + 1 < len(lines):
                    metadata["registration_number"] = lines[i + 1].strip()

        # ---- SERIAL NO (PREFERRED) ----
        for lab in serial_labels:
            if lab.lower() in low and not metadata["certificate_si_no"]:
                if ":" in ln:
                    metadata["certificate_si_no"] = ln.split(":", 1)[1].strip()
                elif i + 1 < len(lines):
                    metadata["certificate_si_no"] = lines[i + 1].strip()

        # ---- ISSUE DATE ----
        for lab in issue_date_labels:
            if lab.lower() in low and not metadata["issue_date"]:
                d = find_date([ln])
                if not d and i + 1 < len(lines):
                    d = find_date([lines[i + 1]])
                metadata["issue_date"] = d

    # ---- DOB FALLBACK (SSC) ----
    if not metadata["certificate_si_no"]:
        for i, ln in enumerate(lines):
            low = ln.lower()
            for lab in dob_labels:
                if lab.lower() in low:
                    d = find_date([ln])
                    if not d and i + 1 < len(lines):
                        d = find_date([lines[i + 1]])
                    metadata["certificate_si_no"] = d
                    break

    # -------- FALLBACKS --------

    if not metadata["issue_date"]:
        metadata["issue_date"] = find_date(lines)

    if not metadata["student_name"]:
        candidates = [
            ln for ln in lines[:10]
            if 2 <= len(ln.split()) <= 6 and len(ln) < 60
        ]
        if candidates:
            metadata["student_name"] = candidates[0]

    # -------- CLEANUP --------

    for k in metadata:
        metadata[k] = (metadata[k] or "").strip()

    return metadata


# ===================== FULL OCR PIPELINE =====================

def ocr_extract_metadata(filepath: str) -> Dict[str, str]:
    lines = extract_lines_from_image(filepath)
    parsed = parse_metadata(lines)
    parsed["_raw_lines"] = lines
    return parsed
