"""
PyChain Sentinel - Blockchain engine
Sprint 2: Validación del génesis, dificultad dinámica, modularización
Sprint 4: Soporte para firmas digitales ECDSA
"""
import time
from typing import List, Optional, Tuple

from core.block import Block

try:
    from core.crypto import verify_signature
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


# Ajuste automático cada N bloques
DIFFICULTY_ADJUSTMENT_INTERVAL = 5
TARGET_BLOCK_TIME_SECONDS = 10        # objetivo: 1 bloque cada 10 seg


class PyChainSentinel:
    def __init__(self, difficulty: int = 3, store=None):
        self.difficulty = difficulty
        self.store = store
        self.chain: List[Block] = []
        self._mine_times: List[float] = []

        if store:
            loaded = store.load()
            if loaded:
                self.chain = loaded
            else:
                self._create_genesis()
                store.save(self.chain)
        else:
            self._create_genesis()

    def _create_genesis(self):
        genesis = Block(0, "GENESIS", "0", self.difficulty)
        self.chain = [genesis]

    def add_block(self, user: str, action: str,
                  signature: str = None, public_key: str = None) -> Block:
        t0 = time.time()
        last = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            data={"op": user, "ev": action},
            previous_hash=last.hash,
            difficulty=self.difficulty,
            signature=signature,
            public_key=public_key,
        )
        elapsed = time.time() - t0
        self._mine_times.append(elapsed)
        self.chain.append(new_block)

        if self.store:
            self.store.save(self.chain)

        if len(self.chain) % DIFFICULTY_ADJUSTMENT_INTERVAL == 0:
            self._adjust_difficulty()

        return new_block

    def audit(self, cadena: list = None) -> Tuple[bool, Optional[int], str]:
        if cadena is not None:
            chain_a_validar = cadena
        elif self.store:
            chain_a_validar = self.store.load()
            self.chain = chain_a_validar
        else:
            chain_a_validar = self.chain

        for i, block in enumerate(chain_a_validar):
            recalculated = block.calculate_hash()

            if recalculated != block.hash:
                return False, i, (
                    f"Bloque #{i} CORRUPTO: el contenido fue alterado. "
                    f"Hash esperado {recalculated[:16]}... "
                    f"vs guardado {block.hash[:16]}..."
                )

            if i > 0 and block.previous_hash != chain_a_validar[i - 1].hash:
                return False, i, (
                    f"Bloque #{i}: previous_hash no coincide con hash del bloque #{i-1}. "
                    "La cadena fue rota."
                )

            if block.signature:
                if not block.public_key:
                    return False, i, (
                        f"Bloque #{i} CORRUPTO: tiene firma digital pero no clave "
                        "pública asociada para verificarla."
                    )
                if not CRYPTO_AVAILABLE:
                    return False, i, (
                        f"Bloque #{i}: no se puede verificar su firma digital "
                        "(falta instalar la librería 'cryptography')."
                    )
                if not verify_signature(block.data, block.signature, block.public_key):
                    return False, i, (
                        f"Bloque #{i} CORRUPTO: la firma digital no es válida. "
                        "El contenido no corresponde a quien dice haberlo firmado."
                    )

        return True, None, "Cadena íntegra. Todos los bloques son originales."

    def reemplazar_cadena(self, cadena_raw: list):
        from core.block import Block

        nueva_cadena = []
        for b in cadena_raw:
            bloque = Block(
                index=b["index"],
                data=b["data"],
                previous_hash=b["previous_hash"],
                difficulty=self.difficulty,
                nonce=b["nonce"],
                timestamp=b["timestamp"],
                signature=b.get("signature"),
                public_key=b.get("public_key"),
            )
            bloque.hash = b["hash"]
            nueva_cadena.append(bloque)

        cadena_temp = self.chain
        is_valid, _, _ = self.audit(cadena=nueva_cadena)

        if is_valid:
            self.chain = nueva_cadena
            if self.store:
                self.store.save(self.chain)
            print("✅ Cadena reemplazada exitosamente.")
        else:
            self.chain = cadena_temp
            print("❌ Cadena del vecino inválida, manteniendo la propia.")

    def _adjust_difficulty(self):
        if len(self._mine_times) < DIFFICULTY_ADJUSTMENT_INTERVAL:
            return
        recent = self._mine_times[-DIFFICULTY_ADJUSTMENT_INTERVAL:]
        avg = sum(recent) / len(recent)

        if avg < TARGET_BLOCK_TIME_SECONDS * 0.5 and self.difficulty < 6:
            self.difficulty += 1
        elif avg > TARGET_BLOCK_TIME_SECONDS * 2 and self.difficulty > 1:
            self.difficulty -= 1

    def get_block(self, index: int) -> Optional[Block]:
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def summary(self) -> dict:
        valid, corrupt_idx, msg = self.audit()
        return {
            "total_blocks": len(self.chain),
            "difficulty":   self.difficulty,
            "is_valid":     valid,
            "corrupt_index": corrupt_idx,
            "status_msg":   msg,
            "last_hash":    self.chain[-1].hash if self.chain else None,
        }