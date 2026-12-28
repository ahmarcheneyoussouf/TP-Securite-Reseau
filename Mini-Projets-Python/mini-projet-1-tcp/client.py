#!/usr/bin/env python3
"""Mini-projet 1 — Client TCP (sockets)
Cours M2 Télécommunications — ESMT Dakar.
Se connecte au serveur, envoie des messages saisis au clavier et affiche les réponses.
"""
import socket

HOST = "127.0.0.1"   # adresse du serveur (à adapter : IP de la VM serveur)
PORT = 5000

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
        cli.connect((HOST, PORT))
        print(f"[Client] Connecté à {HOST}:{PORT}. Tapez 'bye' pour quitter.")
        while True:
            message = input("> ").strip()
            if not message:
                continue
            cli.sendall(message.encode("utf-8"))
            data = cli.recv(1024)
            if not data:
                break
            print(data.decode("utf-8").strip())
            if message.lower() == "bye":
                break

if __name__ == "__main__":
    main()
