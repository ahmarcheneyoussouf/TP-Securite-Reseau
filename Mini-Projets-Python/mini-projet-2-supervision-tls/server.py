#!/usr/bin/env python3
"""Mini-projet 2 — Agent de supervision système sécurisé (serveur TLS)
Cours M2 Télécommunications — ESMT Dakar.

L'agent tourne sur la machine supervisée. Il expose, via un canal TLS,
des métriques système (CPU, RAM, disque, OS) à un administrateur distant,
protégé par :
  - chiffrement TLS (certificat auto-signé avec SAN IP)
  - authentification par jeton (token)
  - liste blanche d'adresses IP autorisées (whitelist)
"""
import socket
import ssl
import json
import platform
import psutil

HOST = "0.0.0.0"
PORT = 8443

CERT_FILE = "server.crt"
KEY_FILE = "server.key"

# Jeton partagé (à stocker hors du code en production : variable d'env / fichier protégé)
AUTH_TOKEN = "S3cret-Token-ESMT"

# Liste blanche : seules ces IP peuvent dialoguer avec l'agent
WHITELIST = {"127.0.0.1", "192.168.40.132"}

def collect_metrics() -> dict:
    """Collecte les indicateurs système via psutil / platform."""
    return {
        "hote": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "ram_percent": psutil.virtual_memory().percent,
        "disque_percent": psutil.disk_usage("/").percent,
        "nb_processus": len(psutil.pids()),
    }

def main():
    # Contexte TLS côté serveur
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"[Agent] Supervision TLS en écoute sur {HOST}:{PORT} ...")

        with context.wrap_socket(srv, server_side=True) as tls_srv:
            while True:
                try:
                    conn, addr = tls_srv.accept()
                except ssl.SSLError as e:
                    print(f"[Agent] Handshake TLS échoué : {e}")
                    continue

                ip_client = addr[0]
                with conn:
                    # Contrôle liste blanche
                    if ip_client not in WHITELIST:
                        print(f"[Agent] REFUS (hors whitelist) : {ip_client}")
                        conn.sendall(b'{"erreur": "IP non autorisee"}')
                        continue

                    data = conn.recv(1024).decode("utf-8").strip()
                    # Authentification par jeton
                    if data != AUTH_TOKEN:
                        print(f"[Agent] REFUS (jeton invalide) : {ip_client}")
                        conn.sendall(b'{"erreur": "Jeton invalide"}')
                        continue

                    metrics = collect_metrics()
                    conn.sendall(json.dumps(metrics).encode("utf-8"))
                    print(f"[Agent] Métriques envoyées à {ip_client}")

if __name__ == "__main__":
    main()
