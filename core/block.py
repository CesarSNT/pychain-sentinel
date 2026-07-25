"""
PyChain Sentinel - Block
"""
import hashlib
import json
import datetime


class Block:
    def __init__(self, index: int, data, previous_hash: str,
                 difficulty: int, nonce: int = 0, timestamp: str = None,
                 signature: str = None, public_key: str = None):
        self.index = index
        self.timestamp = timestamp or datetime.datetime.utcnow().isoformat()
        self.data = data
        self.previous_hash = previous_hash
        self.difficulty = difficulty
        self.nonce = nonce
        self.signature = signature      
        self.public_key = public_key    
        self.hash = self._mine() if not timestamp else self.calculate_hash()

    # ── serialización ────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "index":         self.index,
            "timestamp":     self.timestamp,
            "data":          self.data,
            "previous_hash": self.previous_hash,
            "nonce":         self.nonce,
            "signature":     self.signature,
            "public_key":    self.public_key,
        }

    def calculate_hash(self) -> str:
        block_string = json.dumps(self.to_dict(), sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    # ── minado ────────────────────────────────────────────────────────────────

    def _mine(self) -> str:
        target = "0" * self.difficulty
        candidate = self.calculate_hash()
        while not candidate.startswith(target):
            self.nonce += 1
            candidate = self.calculate_hash()
        return candidate

    # ── representación ───────────────────────────────────────────────────────

    def __repr__(self) -> str:
        return (f"Block(#{self.index} | ts={self.timestamp} | "
                f"hash={self.hash[:12]}... | nonce={self.nonce})")
