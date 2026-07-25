"""
Permite correr varios nodos simultáneamente en diferentes puertos.

Uso:
    python nodo_runner.py 5000   <- nodo 1
    python nodo_runner.py 5001   <- nodo 2 (en otra terminal)
    python nodo_runner.py 5002   <- nodo 3 (en otra terminal)
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.blockchain import PyChainSentinel
from core.node import Node
from storage.sqlite_store import SqliteStore
from storage.json_store import JsonStore


def main():
    # ── Leer el puerto desde el argumento ────────────────────────────────────
    if len(sys.argv) < 2:
        print("Uso: python nodo_runner.py <puerto>")
        print("Ejemplo: python nodo_runner.py 5000")
        sys.exit(1)

    port = int(sys.argv[1])
    host = "localhost"

    # ── Crear blockchain con base de datos propia por nodo ───────────────────
    try:
        store = SqliteStore(f"pychain_nodo_{port}.db")
    except ImportError:
        store = JsonStore(f"blockchain_nodo_{port}.json")

    blockchain = PyChainSentinel(difficulty=3, store=store)
    nodo = Node(host, port, blockchain)

    # ── Iniciar el nodo ───────────────────────────────────────────────────────
    nodo.iniciar()

    # ── Menú interactivo ──────────────────────────────────────────────────────
    while True:
        print(f"\n{'='*50}")
        print(f"  NODO P2P — Puerto {port}")
        print(f"  Bloques: {len(blockchain.chain)} | "
              f"Vecinos: {len(nodo.peers)}")
        print(f"{'='*50}")
        print(" 1. Registrar actividad y difundir")
        print(" 2. Ver historial")
        print(" 3. Conectar con vecino")
        print(" 4. Ejecutar auditoría")
        print(" 5. Ver vecinos conectados")
        print(" 0. Salir")

        op = input("\n  Selecciona una opción: ").strip()

        if op == "1":
            u = input("  Responsable: ").strip()
            e = input("  Acción: ").strip()
            if u and e:
                block = blockchain.add_block(u, e)
                print(f"\n  ✅ Bloque #{block.index} minado")
                print(f"     Hash: {block.hash[:32]}...")
                # Difundir a todos los vecinos
                nodo.difundir()
            else:
                print("  ⚠️ Responsable y acción son obligatorios.")

        elif op == "2":
            print("\n  ── HISTORIAL ────────────────────────────────")
            for b in blockchain.chain:
                if isinstance(b.data, dict):
                    label = f"{b.data.get('op')} → {b.data.get('ev')}"
                else:
                    label = str(b.data)
                print(f"  #{b.index:03d} | {b.timestamp[:19]} | {label}")

        elif op == "3":
            peer_port = input("  Puerto del vecino: ").strip()
            if peer_port.isdigit():
                nodo.agregar_peer("localhost", int(peer_port))
            else:
                print("  ⚠️ Puerto inválido.")

        elif op == "4":
            is_valid, corrupt_idx, msg = blockchain.audit()
            if is_valid:
                print(f"\n  ✅ {msg}")
            else:
                print(f"\n  ❌ {msg}")

        elif op == "5":
            if nodo.peers:
                print("\n  Vecinos conectados:")
                for h, p in nodo.peers:
                    print(f"  → {h}:{p}")
            else:
                print("\n  No hay vecinos conectados aún.")

        elif op == "0":
            print("  Cerrando nodo...")
            break


if __name__ == "__main__":
    main() 
    