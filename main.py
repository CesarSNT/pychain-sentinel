"""
PyChain Sentinel V2.0 — Punto de entrada principal
Menú de consola mejorado. Para el dashboard usa: streamlit run dashboard.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.blockchain import PyChainSentinel
from storage.json_store import JsonStore

store = JsonStore("blockchain_data.json")
STORE_TYPE = "JSON"

try:
    from core.crypto import generate_keypair, sign_data, verify_signature, fingerprint, save_keypair
    CRYPTO_OK = True
except ImportError:
    CRYPTO_OK = False


def menu():
    sentinel = PyChainSentinel(difficulty=3, store=store)
    print(f"\n  Almacenamiento: {STORE_TYPE} | "
          f"Firma digital: {'activa' if CRYPTO_OK else 'no disponible (pip install cryptography)'}")

    while True:
        print("\n" + "="*50)
        print("      PYCHAIN SENTINEL V2.0 — CONSOLA")
        print("="*50)
        print(" 1. Registrar Actividad")
        print(" 2. Ver Historial de Bloques")
        print(" 3. Ejecutar Auditoría")
        print(" 4. Resumen de la cadena")
        if CRYPTO_OK:
            print(" 5. Generar par de claves (ECDSA)")
            print(" 6. Registrar con firma digital")
        print(" 0. Salir")

        op = input("\n  Selecciona una opción: ").strip()

        if op == "1":
            u = input("  Responsable: ").strip()
            e = input("  Acción: ").strip()
            if not u or not e:
                print("  ⚠️  Responsable y acción son obligatorios.")
                continue
            block = sentinel.add_block(u, e)
            print(f"\n  ✅ Bloque #{block.index} registrado")
            print(f"     Hash:  {block.hash[:32]}...")
            print(f"     Nonce: {block.nonce}")

        elif op == "2":
            print("\n  ── LIBRO MAYOR ──────────────────────────────")
            for b in sentinel.chain:
                label = b.data if isinstance(b.data, str) else \
                        f"{b.data.get('op')} → {b.data.get('ev')}"
                sig_icon = "🔏" if b.signature else "  "
                print(f"  {sig_icon} #{b.index:03d} | {b.timestamp[:19]} | {label}")
                print(f"         Hash: {b.hash[:40]}...")

        elif op == "3":
            print("\n  🔍 Ejecutando auditoría completa...")
            is_valid, corrupt_idx, msg = sentinel.audit()
            if is_valid:
                print(f"\n  ✅ {msg}")
            else:
                print(f"\n  ❌ {msg}")

        elif op == "4":
            s = sentinel.summary()
            print(f"\n  Bloques totales : {s['total_blocks']}")
            print(f"  Dificultad      : {s['difficulty']}")
            print(f"  Estado          : {'✅ Válida' if s['is_valid'] else '❌ Corrupta'}")
            if s['last_hash']:
                print(f"  Último hash     : {s['last_hash'][:32]}...")

        elif op == "5" and CRYPTO_OK:
            username = input("  Nombre de usuario para las claves: ").strip()
            priv, pub = generate_keypair()
            save_keypair(username, priv, pub)
            print(f"\n  ✅ Claves guardadas en keys/{username}_*.pem")
            print(f"     Huella pública: {fingerprint(pub)}")

        elif op == "6" and CRYPTO_OK:
            username = input("  Usuario (debe tener claves generadas): ").strip()
            try:
                from core.crypto import load_private_key, load_public_key
                priv_pem = load_private_key(username)
                pub_pem  = load_public_key(username)
                action   = input("  Acción a registrar: ").strip()
                data_to_sign = {"op": username, "ev": action}
                sig = sign_data(data_to_sign, priv_pem)
                block = sentinel.add_block(username, action,
                                           signature=sig, public_key=pub_pem)
                print(f"\n  ✅ Bloque #{block.index} registrado con firma ECDSA")
                ok = verify_signature(data_to_sign, sig, pub_pem)
                print(f"     Verificación de firma: {'✅ válida' if ok else '❌ inválida'}")
            except FileNotFoundError:
                print(f"\n  ⚠️  No se encontraron claves para '{username}'. "
                      "Usa la opción 5 primero.")

        elif op == "0":
            print("\n  Cerrando PyChain Sentinel. Hasta pronto.")
            break
        else:
            print("  Opción no válida.")


if __name__ == "__main__":
    menu()
