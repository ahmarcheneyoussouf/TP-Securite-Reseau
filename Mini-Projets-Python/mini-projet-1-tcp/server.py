#!/usr/bin/env python3
"""Mini-projet 1 — Serveur TCP (sockets)
Cours M2 Télécommunications — ESMT Dakar.
Serveur à l'écoute qui accepte un client, reçoit ses messages et répond.
"""
import socket

HOST = "0.0.0.0"   # écoute sur toutes les interfaces
PORT = 5000

def main():
    # Création du socket TCP (IPv4, flux)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"[Serveur] En écoute sur {HOST}:{PORT} ...")

        conn, addr = srv.accept()
        with conn:
            print(f"[Serveur] Connexion de {addr[0]}:{addr[1]}")
            while True:
                data = conn.recv(1024)
                if not data:
                    print("[Serveur] Client déconnecté.")
                    break
                message = data.decode("utf-8").strip()
                print(f"[Client] {message}")
                if message.lower() == "bye":
                    conn.sendall("Au revoir !\n".encode("utf-8"))
                    break
                # Réponse (echo enrichi)
                reponse = f"Reçu : {message}\n"
                conn.sendall(reponse.encode("utf-8"))

if __name__ == "__main__":
    main()
