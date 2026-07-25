"""
Correr: pytest tests/ -v
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
import json
import tempfile

from core.block import Block
from core.blockchain import PyChainSentinel
from storage.json_store import JsonStore


# ── fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def clean_chain():
    """Blockchain en memoria, sin persistencia."""
    return PyChainSentinel(difficulty=1)


@pytest.fixture
def chain_with_blocks():
    bc = PyChainSentinel(difficulty=1)
    bc.add_block("Alice", "Login al sistema")
    bc.add_block("Bob",   "Modificó registro #42")
    bc.add_block("Alice", "Exportó reporte PDF")
    return bc


@pytest.fixture
def tmp_json_store(tmp_path):
    return JsonStore(str(tmp_path / "test_chain.json"))


# ── tests: Block ──────────────────────────────────────────────────────────────

class TestBlock:
    def test_hash_is_string(self):
        b = Block(0, "TEST", "0", difficulty=1)
        assert isinstance(b.hash, str)
        assert len(b.hash) == 64        # SHA-256 = 64 hex chars

    def test_proof_of_work(self):
        difficulty = 2
        b = Block(0, "TEST", "0", difficulty=difficulty)
        assert b.hash.startswith("0" * difficulty)

    def test_timestamp_is_iso(self):
        b = Block(0, "TEST", "0", difficulty=1)
        # El timestamp debe tener formato ISO 8601 (contiene T y -)
        assert "T" in b.timestamp
        assert "-" in b.timestamp

    def test_to_dict_has_required_keys(self):
        b = Block(0, "TEST", "0", difficulty=1)
        d = b.to_dict()
        for key in ("index", "timestamp", "data", "previous_hash", "nonce"):
            assert key in d

    def test_changing_data_changes_hash(self):
        b = Block(0, {"op": "Alice", "ev": "login"}, "0", difficulty=1)
        original_hash = b.calculate_hash()
        b.data = {"op": "Alice", "ev": "HACKEADO"}
        new_hash = b.calculate_hash()
        assert original_hash != new_hash


# ── tests: Blockchain ─────────────────────────────────────────────────────────

class TestBlockchain:
    def test_genesis_block_exists(self, clean_chain):
        assert len(clean_chain.chain) == 1
        assert clean_chain.chain[0].data == "GENESIS"
        assert clean_chain.chain[0].index == 0

    def test_genesis_previous_hash_is_zero(self, clean_chain):
        assert clean_chain.chain[0].previous_hash == "0"

    def test_add_block_increases_length(self, clean_chain):
        initial = len(clean_chain.chain)
        clean_chain.add_block("Alice", "Test")
        assert len(clean_chain.chain) == initial + 1

    def test_block_links_to_previous(self, clean_chain):
        clean_chain.add_block("Alice", "Acción 1")
        clean_chain.add_block("Bob",   "Acción 2")
        for i in range(1, len(clean_chain.chain)):
            assert (clean_chain.chain[i].previous_hash
                    == clean_chain.chain[i - 1].hash)

    def test_audit_valid_chain(self, chain_with_blocks):
        is_valid, idx, msg = chain_with_blocks.audit()
        assert is_valid is True
        assert idx is None

    def test_audit_detects_data_tampering(self, chain_with_blocks):
        # Manipulamos directamente el dato en memoria
        chain_with_blocks.chain[1].data = {"op": "Alice", "ev": "HACKEADO"}
        is_valid, idx, msg = chain_with_blocks.audit()
        assert is_valid is False
        assert idx == 1

    def test_audit_detects_genesis_tampering(self, chain_with_blocks):
        # También debe detectar manipulación del génesis
        chain_with_blocks.chain[0].data = "FAKE_GENESIS"
        is_valid, idx, msg = chain_with_blocks.audit()
        assert is_valid is False
        assert idx == 0

    def test_get_block_valid_index(self, chain_with_blocks):
        b = chain_with_blocks.get_block(0)
        assert b is not None
        assert b.index == 0

    def test_get_block_invalid_index(self, chain_with_blocks):
        b = chain_with_blocks.get_block(999)
        assert b is None

    def test_summary_keys(self, chain_with_blocks):
        s = chain_with_blocks.summary()
        for key in ("total_blocks", "difficulty", "is_valid", "last_hash"):
            assert key in s


# ── tests: JsonStore ─────────────────────────────────────────────────────────

class TestJsonStore:
    def test_save_and_load(self, tmp_json_store):
        bc = PyChainSentinel(difficulty=1, store=tmp_json_store)
        bc.add_block("Alice", "Guardado")
        bc.add_block("Bob",   "También guardado")

        # Carga desde disco
        loaded = tmp_json_store.load()
        assert loaded is not None
        assert len(loaded) == 3   # génesis + 2

    def test_load_nonexistent_returns_none(self, tmp_path):
        store = JsonStore(str(tmp_path / "no_existe.json"))
        assert store.load() is None

    def test_chain_survives_reload(self, tmp_json_store):
        bc1 = PyChainSentinel(difficulty=1, store=tmp_json_store)
        bc1.add_block("Cesar", "Sprint 2 completado")

        bc2 = PyChainSentinel(difficulty=1, store=tmp_json_store)
        assert len(bc2.chain) == 2
        assert bc2.chain[1].data["op"] == "Cesar"
