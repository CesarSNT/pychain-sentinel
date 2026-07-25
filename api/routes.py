"""
FastAPI con endpoints completos.
Instalar: pip install fastapi uvicorn

Correr: uvicorn api.routes:app --reload --port 8000
"""
from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from typing import Optional
from datetime import datetime, timedelta

try:
    from fastapi import FastAPI, HTTPException, Depends, status
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
    from pydantic import BaseModel
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from core.blockchain import PyChainSentinel
from storage.sqlite_store import SqliteStore
from storage.json_store import JsonStore

# ── configuración ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="PyChain Sentinel API",
    description="Motor de blockchain para auditoría inmutable de registros.",
    version="2.0.0",
) if FASTAPI_AVAILABLE else None

if app:
    # ALLOWED_ORIGINS: lista separada por comas (ej. "https://miapp.com,https://otra.com").
    # Sin configurar, mantiene "*" para no romper el uso local/demo.
    _allowed_origins_env = os.environ.get("ALLOWED_ORIGINS", "*")
    _allowed_origins = (
        ["*"] if _allowed_origins_env == "*"
        else [o.strip() for o in _allowed_origins_env.split(",") if o.strip()]
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_allowed_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# API_KEY protege los endpoints de escritura (POST /block, DELETE /chain/reset).
# Sin configurar, no se exige nada (comportamiento igual que antes de este cambio).
API_KEY = os.environ.get("API_KEY")
_security = HTTPBearer(auto_error=False)


def verificar_api_key(credentials: HTTPAuthorizationCredentials = Depends(_security)):
    if not API_KEY:
        return
    if not credentials or credentials.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida o ausente. Usa el header 'Authorization: Bearer <API_KEY>'.",
        )


# Usa SQLite si está disponible, sino JSON.
# DATA_DIR permite montar un volumen de Docker independiente para este servicio.
_data_dir = os.environ.get("DATA_DIR", ".")
os.makedirs(_data_dir, exist_ok=True)
try:
    store = SqliteStore(os.path.join(_data_dir, "pychain.db"))
except ImportError:
    store = JsonStore(os.path.join(_data_dir, "blockchain_data.json"))

blockchain = PyChainSentinel(difficulty=3, store=store)


# ── schemas Pydantic ──────────────────────────────────────────────────────────

class AddBlockRequest(BaseModel):
    user: str
    action: str
    signature: Optional[str] = None
    public_key: Optional[str] = None

class BlockResponse(BaseModel):
    index: int
    timestamp: str
    data: dict
    previous_hash: str
    nonce: int
    hash: str
    signature: Optional[str] = None

class AuditResponse(BaseModel):
    is_valid: bool
    corrupt_index: Optional[int]
    message: str
    checked_at: str

class ChainSummary(BaseModel):
    total_blocks: int
    difficulty: int
    is_valid: bool
    last_hash: Optional[str]


# ── endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
def root():
    return {
        "project": "PyChain Sentinel",
        "version": "2.0.0",
        "status": "online",
        "docs": "/docs",
    }


@app.get("/chain", tags=["Blockchain"])
def get_chain():
    """Retorna todos los bloques de la cadena."""
    return [
        {
            "index":         b.index,
            "timestamp":     b.timestamp,
            "data":          b.data,
            "previous_hash": b.previous_hash,
            "nonce":         b.nonce,
            "hash":          b.hash,
            "has_signature": bool(b.signature),
        }
        for b in blockchain.chain
    ]


@app.get("/chain/{index}", tags=["Blockchain"])
def get_block(index: int):
    """Retorna un bloque específico por su índice."""
    block = blockchain.get_block(index)
    if not block:
        raise HTTPException(status_code=404, detail=f"Bloque #{index} no existe.")
    return {
        "index":         block.index,
        "timestamp":     block.timestamp,
        "data":          block.data,
        "previous_hash": block.previous_hash,
        "nonce":         block.nonce,
        "hash":          block.hash,
        "signature":     block.signature,
        "public_key":    block.public_key,
    }


@app.post("/block", tags=["Blockchain"], status_code=201,
          dependencies=[Depends(verificar_api_key)])
def add_block(req: AddBlockRequest):
    """Añade un nuevo bloque a la cadena."""
    if not req.user.strip() or not req.action.strip():
        raise HTTPException(status_code=400,
                            detail="Usuario y acción son obligatorios.")
    block = blockchain.add_block(
        user=req.user,
        action=req.action,
        signature=req.signature,
        public_key=req.public_key,
    )
    return {
        "message": f"Bloque #{block.index} minado exitosamente.",
        "index":   block.index,
        "hash":    block.hash,
        "nonce":   block.nonce,
    }


@app.get("/audit", tags=["Auditoría"], response_model=AuditResponse)
def audit_chain():
    """Ejecuta la auditoría completa de integridad de la cadena."""
    is_valid, corrupt_idx, message = blockchain.audit()
    return AuditResponse(
        is_valid=is_valid,
        corrupt_index=corrupt_idx,
        message=message,
        checked_at=datetime.utcnow().isoformat(),
    )


@app.get("/summary", tags=["Info"], response_model=ChainSummary)
def summary():
    """Resumen del estado actual de la blockchain."""
    s = blockchain.summary()
    return ChainSummary(
        total_blocks=s["total_blocks"],
        difficulty=s["difficulty"],
        is_valid=s["is_valid"],
        last_hash=s["last_hash"],
    )


@app.delete("/chain/reset", tags=["Admin"],
            dependencies=[Depends(verificar_api_key)])
def reset_chain():
    """⚠️ PELIGROSO: Borra toda la cadena y crea un nuevo génesis."""
    global blockchain
    if isinstance(store, SqliteStore):
        from sqlalchemy.orm import Session
        from storage.sqlite_store import BlockRecord
        with Session(store.engine) as session:
            session.query(BlockRecord).delete()
            session.commit()
    blockchain = PyChainSentinel(difficulty=3, store=store)
    return {"message": "Cadena reseteada. Nuevo bloque génesis creado."}
