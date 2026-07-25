"""
PyChain Sentinel - JSON Store
Sprint 2: almacenamiento modularizado y desacoplado del engine
"""
import json
import os
from typing import List, Optional

from core.block import Block


class JsonStore:
    def __init__(self, file_path: str = "blockchain_data.json"):
        self.file_path = file_path

    def save(self, chain: List[Block]) -> bool:
        try:
            data = []
            for b in chain:
                entry = b.to_dict()
                entry["hash"] = b.hash
                data.append(entry)
            with open(self.file_path, "w") as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"[JsonStore] Error guardando: {e}")
            return False

    def load(self) -> Optional[List[Block]]:
        if not os.path.exists(self.file_path):
            return None
        if os.path.getsize(self.file_path) == 0:
            return None
        try:
            with open(self.file_path, "r") as f:
                raw = json.load(f)
            chain = []
            for b in raw:
                block = Block(
                    index=b["index"],
                    data=b["data"],
                    previous_hash=b["previous_hash"],
                    difficulty=3,
                    nonce=b["nonce"],
                    timestamp=b["timestamp"],
                    signature=b.get("signature"),
                    public_key=b.get("public_key"),
                )
                block.hash = b["hash"]
                chain.append(block)
            return chain
        except json.JSONDecodeError:
            print("[JsonStore] Archivo JSON malformado.")
            return None
        except Exception as e:
            print(f"[JsonStore] Error cargando: {e}")
            return None
