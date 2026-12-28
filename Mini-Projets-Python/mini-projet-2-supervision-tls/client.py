#!/usr/bin/env python3
"""Mini-projet 2 — Client administrateur (supervision TLS)
Cours M2 Télécommunications — ESMT Dakar.

Se connecte à l'agent via TLS, s'authentifie par jeton et affiche
les métriques système renvoyées.
"""
import socket
import ssl
import json

SERVER_IP = "192.168.40.131"   # IP de la machine supervisée (agent)
PORT = 8443
CERT_FILE = "server.crt"        # certificat de l'agent (pour vérifier son identité)
AUTH_TOKEN = "S3cret-Token-ESMT"

def main():
    # Contexte TLS côté client : on vérifie le certificat de l'agent
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERT_FILE)
    # Le certificat auto-signé contient un SAN IP → la vérification du nom d'hôte fonctionne
    context.check_hostname = True
    context.verify_mode = ssl.CERT_REQUIRED

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
        with context.wrap_socket(cli, server_hostname=SERVER_IP) as tls:
            tls.connect((SERVER_IP, PORT))
            # Envoi du jeton d'authentification
            tls.sendall(AUTH_TOKEN.encode("utf-8"))
            data = tls.recv(4096).decode("utf-8")

    try:
        infos = json.loads(data)
    except json.JSONDecodeError:
        print("Réponse inattendue :", data)
        return

    if "erreur" in infos:
        print("Accès refusé :", infos["erreur"])
        return

    print("=== Supervision ===")
    print(f"Hôte        : {infos['hote']}")
    print(f"OS          : {infos['os']}")
    print(f"CPU         : {infos['cpu_percent']} %")
    print(f"RAM         : {infos['ram_percent']} %")
    print(f"Disque /    : {infos['disque_percent']} %")
    print(f"Processus   : {infos['nb_processus']}")

if __name__ == "__main__":
    main()
