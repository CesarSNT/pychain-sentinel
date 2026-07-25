"""
Cada nodo es cliente y servidor al mismo tiempo.
"""
import socket
import threading
import json
import os
import hashlib
import hmac


class Node:
    def __init__(self, host: str, port: int, blockchain, secret: str = None):
        self.host = host
        self.port = port
        self.blockchain = blockchain
        self.peers = []
        self.activo = False
        # Secreto compartido para autenticar mensajes P2P (HMAC-SHA256).
        # Si no se configura (NODE_SECRET sin definir), el nodo acepta
        # cualquier mensaje igual que antes de este cambio.
        self.secret = secret if secret is not None else os.environ.get("NODE_SECRET")

    def iniciar(self):
        """Arranca el servidor en segundo plano."""
        self.activo = True
        hilo = threading.Thread(target=self._escuchar)
        hilo.daemon = True
        hilo.start()
        print(f"✅ Nodo activo en {self.host}:{self.port}")

    def _escuchar(self):
        """Loop infinito esperando conexiones de otros nodos."""
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Bind siempre en todas las interfaces: self.host es la identidad que
        # este nodo anuncia a sus vecinos (p.ej. el nombre de servicio en Docker),
        # no necesariamente la interfaz local desde la que se puede escuchar.
        servidor.bind(("0.0.0.0", self.port))
        servidor.listen()
        while self.activo:
            conn, addr = servidor.accept()
            hilo = threading.Thread(target=self._manejar, args=(conn,))
            hilo.start()

    def _manejar(self, conn):
        """Recibe y procesa un mensaje de otro nodo."""
        data = b""
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            data += chunk
        try:
            mensaje = self._desempaquetar(data)
            if mensaje is not None:
                self._procesar(mensaje)
        except Exception as e:
            print(f"⚠️ Error procesando mensaje: {e}")
        conn.close()

    # ── AUTENTICACIÓN P2P (HMAC) ────────────────────────────────────────────────

    def _empaquetar(self, mensaje: dict) -> bytes:
        """Serializa un mensaje y lo firma con HMAC-SHA256 si hay secreto configurado."""
        payload_str = json.dumps(mensaje, sort_keys=True)
        firma = None
        if self.secret:
            firma = hmac.new(
                self.secret.encode(), payload_str.encode(), hashlib.sha256
            ).hexdigest()
        return json.dumps({"payload": payload_str, "hmac": firma}).encode()

    def _desempaquetar(self, data: bytes):
        """
        Verifica la firma HMAC de un mensaje recibido (si este nodo exige
        autenticación) y devuelve el mensaje original, o None si se rechaza.
        """
        envoltura = json.loads(data.decode())
        payload_str = envoltura.get("payload")
        firma_recibida = envoltura.get("hmac")

        if self.secret:
            firma_esperada = hmac.new(
                self.secret.encode(), payload_str.encode(), hashlib.sha256
            ).hexdigest()
            if not firma_recibida or not hmac.compare_digest(firma_esperada, firma_recibida):
                print("🚫 Mensaje rechazado: autenticación HMAC inválida.")
                return None

        return json.loads(payload_str)

    # ── MÉTODOS MODIFICADOS ───────────────────────────────────────────────────

    def _procesar(self, mensaje):
        """Aplica la regla de consenso: la cadena más larga gana."""
        if mensaje["tipo"] == "nuevo_bloque":
            cadena_vecino = mensaje["cadena"]
            if len(cadena_vecino) > len(self.blockchain.chain):
                print("🔄 Cadena del vecino es más larga, actualizando...")
                self.blockchain.reemplazar_cadena(cadena_vecino)
            else:
                print("✅ Mi cadena ya está actualizada.")

        elif mensaje["tipo"] == "registrar_peer":
            host = mensaje["host"]
            port = mensaje["port"]
            if (host, port) not in self.peers:
                self.peers.append((host, port))
                print(f"👥 Peer registrado automáticamente: {host}:{port}")

    def agregar_peer(self, host: str, port: int) -> bool:
        """
        Registra un vecino (si no estaba) y le avisa que nos agregue también.
        Devuelve True solo si la notificación fue entregada: al arrancar varios
        contenedores casi al mismo tiempo, el vecino puede no tener su socket
        listo aún, así que el llamador puede usar este valor para reintentar
        sin volver a duplicar el peer en la lista.
        """
        nuevo = (host, port) not in self.peers
        if nuevo:
            self.peers.append((host, port))
            print(f"👥 Vecino agregado: {host}:{port}")

        try:
            mensaje = self._empaquetar({
                "tipo": "registrar_peer",
                "host": self.host,
                "port": self.port
            })
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(3)
            s.connect((host, port))
            s.sendall(mensaje)
            s.close()
            if not nuevo:
                print(f"✅ Peer confirmado en {host}:{port} (tras reintento)")
            return True
        except Exception:
            print(f"⚠️ No se pudo registrar como peer en {host}:{port}")
            return False

    # ── SIN CAMBIOS ───────────────────────────────────────────────────────────

    def difundir(self):
        """Avisa a todos los vecinos cuando se agrega un bloque nuevo."""
        mensaje = self._empaquetar({
            "tipo": "nuevo_bloque",
            "cadena": [
                {**b.to_dict(), "hash": b.hash}
                for b in self.blockchain.chain
            ]
        })

        for peer_host, peer_port in self.peers:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((peer_host, peer_port))
                s.sendall(mensaje)
                s.close()
                print(f"📡 Bloque difundido a {peer_host}:{peer_port}")
            except:
                print(f"⚠️ No se pudo conectar con {peer_host}:{peer_port}")

    def agregar_peer_silencioso(self, host: str, port: int):
        """Registra un vecino sin avisarle (uso interno)."""
        if (host, port) not in self.peers:
            self.peers.append((host, port))