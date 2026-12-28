# Mini-projet 2 — Agent de supervision système sécurisé (TLS)

Cours M2 Télécommunications — ESMT Dakar.

Extension du mini-projet 1 : un **agent** expose des métriques système à un **administrateur distant** via un canal **sécurisé**.

## Sécurité mise en œuvre

| Mesure | Rôle |
|--------|------|
| **TLS** (`ssl`) | Chiffre la communication agent ↔ administrateur |
| **Certificat auto-signé avec SAN IP** | Authentifie l'agent (vérification du nom d'hôte par IP) |
| **Jeton (token)** | Authentifie l'administrateur auprès de l'agent |
| **Liste blanche d'IP** | Restreint les clients autorisés |

## Dépendances

```bash
pip install psutil
```

## 1. Générer le certificat (SAN IP)

Sur la machine agent (remplacer l'IP par celle de l'agent) :

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout server.key -out server.crt -days 365 \
  -subj "/CN=192.168.40.131" \
  -addext "subjectAltName=IP:192.168.40.131"
```

> Le **SAN IP** est indispensable : sans lui, la vérification TLS côté client échoue quand on se connecte par adresse IP.

## 2. Lancer l'agent (machine supervisée)

```bash
python3 server.py
```

## 3. Lancer le client administrateur

Copier `server.crt` sur la machine admin, puis :

```bash
python3 client.py
```

Sortie attendue : hôte, OS, CPU %, RAM %, disque %, nombre de processus.

## 4. Tests de sécurité

- **Jeton invalide** → `{"erreur": "Jeton invalide"}`
- **IP hors liste blanche** → `{"erreur": "IP non autorisee"}`
- **Capture `tcpdump`** sur le port 8443 → trafic **chiffré** (illisible), contrairement à une version en clair.

```bash
sudo tcpdump -i any -A port 8443
```

## Fichiers

- `server.py` — l'agent (serveur TLS + collecte psutil + token + whitelist)
- `client.py` — l'administrateur (client TLS)
