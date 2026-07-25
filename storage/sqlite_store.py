"""
PyChain Sentinel - SQLite Store (Sprint 3)
Persistencia robusta con SQLAlchemy ORM.
Instalar: pip install sqlalchemy
"""
from __future__ import annotations

import datetime
from typing import List, Optional

try:
    from sqlalchemy import Column, Integer, String, Text, DateTime, create_engine
    from sqlalchemy.orm import declarative_base, Session
    SQLALCHEMY_AVAILABLE = True
    Base = declarative_base()
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    Base = object

from core.block import Block


class BlockRecord(Base):
    __tablename__ = "blocks"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    index         = Column(Integer, nullable=False, unique=True)
    timestamp     = Column(String(64), nullable=False)
    data          = Column(Text, nullable=False)
    previous_hash = Column(String(64), nullable=False)
    nonce         = Column(Integer, nullable=False)
    hash          = Column(String(64), nullable=False)
    signature     = Column(Text, nullable=True)
    public_key    = Column(Text, nullable=True)
    created_at    = Column(DateTime, default=datetime.datetime.utcnow)


class SqliteStore:
    def __init__(self, db_path: str = "pychain.db"):
        if not SQLALCHEMY_AVAILABLE:
            raise ImportError("Instala sqlalchemy: pip install sqlalchemy")
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)
        Base.metadata.create_all(self.engine)

    def save(self, chain: List[Block]) -> bool:
        import json
        try:
            with Session(self.engine) as session:
                session.query(BlockRecord).delete()
                for b in chain:
                    rec = BlockRecord(
                        index=b.index,
                        timestamp=b.timestamp,
                        data=json.dumps(b.data, ensure_ascii=False),
                        previous_hash=b.previous_hash,
                        nonce=b.nonce,
                        hash=b.hash,
                        signature=b.signature,
                        public_key=b.public_key,
                    )
                    session.add(rec)
                session.commit()
            return True
        except Exception as e:
            print(f"[SqliteStore] Error guardando: {e}")
            return False

    def load(self) -> Optional[List[Block]]:
        import json
        try:
            with Session(self.engine) as session:
                records = (session.query(BlockRecord)
                           .order_by(BlockRecord.index).all())
                if not records:
                    return None
                chain = []
                for r in records:
                    data = json.loads(r.data)
                    b = Block(
                        index=r.index,
                        data=data,
                        previous_hash=r.previous_hash,
                        difficulty=3,
                        nonce=r.nonce,
                        timestamp=r.timestamp,
                        signature=r.signature,
                        public_key=r.public_key,
                    )
                    b.hash = r.hash
                    chain.append(b)
                return chain
        except Exception as e:
            print(f"[SqliteStore] Error cargando: {e}")
            return None

    def get_block(self, index: int) -> Optional[dict]:
        import json
        with Session(self.engine) as session:
            r = session.query(BlockRecord).filter_by(index=index).first()
            if not r:
                return None
            return {
                "index": r.index,
                "timestamp": r.timestamp,
                "data": json.loads(r.data),
                "previous_hash": r.previous_hash,
                "nonce": r.nonce,
                "hash": r.hash,
                "signature": r.signature,
                "public_key": r.public_key,
            }

    def count(self) -> int:
        with Session(self.engine) as session:
            return session.query(BlockRecord).count()