"""
Firmas digitales ECDSA con la librería `cryptography`.
Instalar: pip install cryptography
"""
from __future__ import annotations

import base64
import json

try:
    from cryptography.hazmat.primitives.asymmetric.ec import (
        SECP256K1, generate_private_key, ECDH,
        EllipticCurvePrivateKey, EllipticCurvePublicKey,
    )
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.exceptions import InvalidSignature
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


def check_crypto():
    if not CRYPTO_AVAILABLE:
        raise ImportError(
            "Instala la librería: pip install cryptography"
        )


# ── generación de claves ──────────────────────────────────────────────────────

def generate_keypair() -> tuple[str, str]:
    """
    Genera un par (private_key_pem, public_key_pem) en formato PEM.
    Guarda la clave privada SOLO localmente; nunca la envíes a la cadena.
    """
    check_crypto()
    private_key = generate_private_key(SECP256K1())
    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    pub_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return priv_pem, pub_pem


def save_keypair(username: str, private_pem: str, public_pem: str,
                 directory: str = "keys"):
    """Guarda las claves en archivos locales."""
    import os
    os.makedirs(directory, exist_ok=True)
    with open(f"{directory}/{username}_private.pem", "w") as f:
        f.write(private_pem)
    with open(f"{directory}/{username}_public.pem", "w") as f:
        f.write(public_pem)


def load_private_key(username: str, directory: str = "keys") -> str:
    with open(f"{directory}/{username}_private.pem") as f:
        return f.read()


def load_public_key(username: str, directory: str = "keys") -> str:
    with open(f"{directory}/{username}_public.pem") as f:
        return f.read()


# ── firma y verificación ─────────────────────────────────────────────────────

def sign_data(data: dict, private_pem: str) -> str:
    """
    Firma un diccionario con la clave privada ECDSA.
    Retorna la firma en base64.
    """
    check_crypto()
    private_key = serialization.load_pem_private_key(
        private_pem.encode(), password=None
    )
    payload = json.dumps(data, sort_keys=True).encode()
    signature = private_key.sign(payload, ec.ECDSA(hashes.SHA256()))
    return base64.b64encode(signature).decode()


def verify_signature(data: dict, signature_b64: str, public_pem: str) -> bool:
    """
    Verifica que `data` fue firmado por quien tiene la clave privada
    correspondiente a `public_pem`.
    Retorna True si la firma es válida, False si no.
    """
    check_crypto()
    try:
        public_key = serialization.load_pem_public_key(public_pem.encode())
        payload = json.dumps(data, sort_keys=True).encode()
        signature = base64.b64decode(signature_b64.encode())
        public_key.verify(signature, payload, ec.ECDSA(hashes.SHA256()))
        return True
    except (InvalidSignature, Exception):
        return False


# ── utilidad para mostrar ─────────────────────────────────────────────────────

def fingerprint(public_pem: str) -> str:
    """Retorna los primeros 16 caracteres de la clave pública para mostrar."""
    # Extrae solo la parte base64 del PEM
    lines = [l for l in public_pem.strip().splitlines()
             if not l.startswith("-----")]
    return "".join(lines)[:16] + "..."
