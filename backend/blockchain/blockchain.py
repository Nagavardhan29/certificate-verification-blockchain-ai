import hashlib
import json
import time
from database.db import db   # MongoDB connection


# ===================== BLOCKCHAIN CLASS =====================

class MongoBlockchain:
    def __init__(self, blocks_collection, difficulty=3):
        self.blocks = blocks_collection
        self.difficulty = difficulty
        self._ensure_genesis()

    # ---------- helpers ----------
    def _hash_block(self, block_no_hash):
        encoded = json.dumps(
            block_no_hash,
            sort_keys=True,
            separators=(',', ':')
        ).encode('utf-8')
        return hashlib.sha256(encoded).hexdigest()

    def _last_block(self):
        return self.blocks.find_one(sort=[("index", -1)])

    def _ensure_genesis(self):
        if self.blocks.count_documents({}) == 0:
            genesis_payload = {
                "index": 0,
                "timestamp": time.time(),
                "tx": "GENESIS",
                "prev_hash": "0" * 64,
                "nonce": 0
            }
            genesis_payload["hash"] = self._pow_hash(genesis_payload)
            self.blocks.insert_one(genesis_payload)

    def _pow_hash(self, block_core):
        nonce = 0
        prefix = "0" * self.difficulty
        core = dict(block_core)

        while True:
            core["nonce"] = nonce
            h = self._hash_block(core)
            if h.startswith(prefix):
                return h
            nonce += 1

    # ---------- public API ----------
    def add_transaction(self, tx_hash):
        last = self._last_block()

        core = {
            "index": last["index"] + 1,
            "timestamp": time.time(),
            "tx": tx_hash,
            "prev_hash": last["hash"]
        }

        core["hash"] = self._pow_hash(core)
        self.blocks.insert_one(core)
        return core

    def is_chain_valid(self):
        cursor = self.blocks.find({}, sort=[("index", 1)])
        prev = None

        for block in cursor:
            core = {
                "index": block["index"],
                "timestamp": block["timestamp"],
                "tx": block["tx"],
                "prev_hash": block["prev_hash"],
                "nonce": block.get("nonce", 0)
            }

            calc_hash = hashlib.sha256(
                json.dumps(core, sort_keys=True, separators=(',', ':')).encode('utf-8')
            ).hexdigest()

            if calc_hash != block["hash"]:
                return False, f"Hash mismatch at block {block['index']}"

            if prev and block["prev_hash"] != prev["hash"]:
                return False, f"Previous hash mismatch at block {block['index']}"

            prev = block

        return True, "Blockchain is valid"


# ===================== FILE HASH =====================

def certificate_hash_file(filepath: str) -> str:
    """
    Hashes the actual certificate file (SHA-256).
    """
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


# ===================== METADATA HASH =====================

def metadata_hash(metadata: dict) -> str:
    """
    Deterministic SHA-256 hash of certificate metadata.
    Matches EXACTLY what the frontend provides.
    """
    allowed = {
        "student_name": metadata.get("student_name", "").strip(),
        "registration_number": metadata.get("registration_number", "").strip(),
        "certificate_si_no": metadata.get("certificate_si_no", "").strip(),
        "issue_date": metadata.get("issue_date", "").strip(),   # normalized elsewhere
        "issuer": metadata.get("issuer", "").strip()            # university code
    }

    canonical = json.dumps(allowed, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# ===================== BLOCKCHAIN INSTANCE =====================

blocks_collection = db["blocks"]
chain = MongoBlockchain(blocks_collection)
