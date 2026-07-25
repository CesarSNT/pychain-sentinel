"""
PyChain Sentinel - Interfaz Web de Nodos P2P (Sprint 6)
Mini aplicación Flask para gestionar los nodos visualmente.
Correr: python node_ui/app.py 5000
"""
import sys
import os
import time
import threading
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, render_template, jsonify, request
from core.blockchain import PyChainSentinel
from core.node import Node
from storage.sqlite_store import SqliteStore
from storage.json_store import JsonStore

# ── Configuración ─────────────────────────────────────────────────────────────

app = Flask(__name__)

# Variables globales del nodo
nodo = None
blockchain = None
port = None
log_mensajes = []   # historial de mensajes del nodo

# En Docker, HOST es el nombre de servicio (DNS interno de la red de Compose);
# en ejecución local sigue siendo "localhost" como antes.
NODE_HOST = os.environ.get("HOST", "localhost")
DATA_DIR = os.environ.get("DATA_DIR", ".")


# ── Inicializar nodo ──────────────────────────────────────────────────────────

def inicializar_nodo(p: int):
    """Crea e inicia el nodo en el puerto indicado."""
    global nodo, blockchain, port
    port = p
    os.makedirs(DATA_DIR, exist_ok=True)

    try:
        store = SqliteStore(os.path.join(DATA_DIR, f"pychain_nodo_{p}.db"))
    except ImportError:
        store = JsonStore(os.path.join(DATA_DIR, f"blockchain_nodo_{p}.json"))

    blockchain = PyChainSentinel(difficulty=3, store=store)
    nodo = Node(NODE_HOST, p, blockchain)
    nodo.iniciar()
    log(f"Nodo iniciado en {NODE_HOST}:{p}")


def conectar_peers_iniciales(peers_env: str, intentos: int = 15, espera: float = 2.0):
    """
    Conecta con los peers declarados en la variable de entorno PEERS
    (formato "host1:puerto1,host2:puerto2"), reintentando porque en
    Docker Compose los contenedores no arrancan todos al mismo tiempo.
    """
    objetivos = []
    for entrada in peers_env.split(","):
        entrada = entrada.strip()
        if not entrada:
            continue
        h, _, p = entrada.partition(":")
        if h and p.isdigit():
            objetivos.append((h, int(p)))

    pendientes = list(objetivos)
    for _ in range(intentos):
        if not pendientes:
            return
        for h, p in list(pendientes):
            if nodo.agregar_peer(h, p):
                pendientes.remove((h, p))
        if pendientes:
            time.sleep(espera)

    for h, p in pendientes:
        log(f"No se pudo conectar con el peer {h}:{p} tras {intentos} intentos")


def log(mensaje: str):
    """Agrega un mensaje al historial."""
    from datetime import datetime
    log_mensajes.append({
        "tiempo": datetime.now().strftime("%H:%M:%S"),
        "mensaje": mensaje
    })
    # Mantener solo los últimos 50 mensajes
    if len(log_mensajes) > 50:
        log_mensajes.pop(0)


# ── Rutas de la API ───────────────────────────────────────────────────────────

@app.route("/")
def inicio():
    """Página principal."""
    return render_template("index.html", port=port)


@app.route("/api/estado")
def estado():
    """Retorna el estado actual del nodo."""
    is_valid, _, msg = blockchain.audit()
    return jsonify({
        "port":         port,
        "activo":       True,
        "total_bloques": len(blockchain.chain),
        "dificultad":   blockchain.difficulty,
        "peers":        nodo.peers,
        "integra":      is_valid,
        "ultimo_hash":  blockchain.chain[-1].hash[:20] + "..." if blockchain.chain else None,
    })


@app.route("/api/bloques")
def bloques():
    """Retorna todos los bloques de la cadena."""
    resultado = []
    for b in blockchain.chain:
        if isinstance(b.data, dict):
            user   = b.data.get("op", "—")
            action = b.data.get("ev", "—")
        else:
            user   = "Sistema"
            action = str(b.data)
        resultado.append({
            "index":     b.index,
            "timestamp": b.timestamp[:19].replace("T", " "),
            "user":      user,
            "action":    action,
            "hash":      b.hash[:20] + "...",
            "nonce":     b.nonce,
        })
    return jsonify(resultado)


@app.route("/api/registrar", methods=["POST"])
def registrar():
    """Registra un nuevo bloque y lo difunde."""
    datos = request.json
    user   = datos.get("user", "").strip()
    action = datos.get("action", "").strip()

    if not user or not action:
        return jsonify({"error": "Usuario y acción son obligatorios"}), 400

    block = blockchain.add_block(user, action)
    nodo.difundir()
    msg = f"Bloque #{block.index} registrado por {user} y difundido"
    log(msg)
    return jsonify({
        "index": block.index,
        "hash":  block.hash[:20] + "...",
        "nonce": block.nonce,
        "msg":   msg,
    })


@app.route("/api/conectar", methods=["POST"])
def conectar():
    """Conecta con un nodo vecino."""
    datos  = request.json
    puerto = datos.get("puerto")
    host   = (datos.get("host") or "localhost").strip()

    if not puerto:
        return jsonify({"error": "Puerto requerido"}), 400

    nodo.agregar_peer(host, int(puerto))
    msg = f"Conectado con nodo en {host}:{puerto}"
    log(msg)
    return jsonify({"ok": True, "msg": msg})


@app.route("/api/auditoria")
def auditoria():
    """Ejecuta la auditoría de integridad."""
    is_valid, corrupt_idx, msg = blockchain.audit()
    log(f"Auditoría: {msg}")
    return jsonify({
        "valida":        is_valid,
        "corrupt_index": corrupt_idx,
        "mensaje":       msg,
    })


@app.route("/api/log")
def get_log():
    """Retorna el historial de mensajes."""
    return jsonify(log_mensajes)


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # PORT (env) tiene prioridad sobre el argumento CLI, así el mismo código
    # sirve para uso local (`python node_ui/app.py 5000`) y para Docker
    # (variable de entorno PORT en docker-compose.yml).
    if os.environ.get("PORT"):
        puerto_nodo = int(os.environ["PORT"])
    elif len(sys.argv) >= 2:
        puerto_nodo = int(sys.argv[1])
    else:
        print("Uso: python node_ui/app.py <puerto_nodo>")
        print("Ejemplo: python node_ui/app.py 5000")
        sys.exit(1)

    inicializar_nodo(puerto_nodo)

    # El dashboard web corre en puerto_nodo + 3000 salvo que WEB_PORT lo sobreescriba
    # Nodo 5000 → Dashboard en 8000
    # Nodo 5001 → Dashboard en 8001
    # Nodo 5002 → Dashboard en 8002
    puerto_web = int(os.environ.get("WEB_PORT", puerto_nodo + 3000))

    peers_env = os.environ.get("PEERS", "")
    if peers_env:
        threading.Thread(
            target=conectar_peers_iniciales, args=(peers_env,), daemon=True
        ).start()

    print(f"Dashboard del nodo disponible en http://localhost:{puerto_web}")
    app.run(host="0.0.0.0", port=puerto_web, debug=False)