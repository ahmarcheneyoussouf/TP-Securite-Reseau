# TP Sécurité Réseau — Sécurité audiovisuelle (ESMT)

**Étudiant :** Ibrahim YOUSSOUF — M1PTM, ESMT Dakar

Travaux pratiques réalisés en environnement virtualisé contrôlé (VMware Workstation), à des fins **strictement éducatives**.

## Architecture de test

| Rôle       | Machine | Adresse IP       | Adresse MAC         |
|------------|---------|------------------|---------------------|
| Attaquant  | Kali    | 192.168.40.132   | 00:0c:29:55:bc:c5   |
| Victime    | Ubuntu  | 192.168.40.131   | 00:0c:29:6b:42:0f   |
| Passerelle | NAT     | 192.168.40.2     | 00:50:56:f9:09:aa   |

---

## TP1 — Attaque par force brute (Ncrack) sur FTP

### Objectif
Illustrer le danger des mots de passe faibles sur un service réseau (FTP).

### Démarche
1. **Scan des ports et des versions** de la victime :
   ```bash
   nmap 192.168.40.131
   nmap -sV 192.168.40.131
   ```
   Port **21/tcp** ouvert, service **vsftpd 3.0.5**.

2. **Test de l'accès anonyme** :
   ```bash
   ftp 192.168.40.131      # user : anonymous
   ```

3. **Création d'un dictionnaire** `passwords.txt` contenant des mots de passe faibles.

4. **Attaque Ncrack** sur le compte `ftpuser` :
   ```bash
   ncrack --user ftpuser -P passwords.txt ftp://192.168.40.131 -oN creds.txt -f
   ```

| Option | Rôle |
|--------|------|
| `--user ftpuser` | Utilisateur cible |
| `-P passwords.txt` | Liste de mots de passe à tester |
| `-oN creds.txt` | Enregistre les résultats |
| `-f` | Arrête dès qu'un mot de passe est trouvé |

### Résultat
Identifiants découverts : **`ftpuser` / `password`** (cassé en ~12 secondes).

![Scan Nmap et acces FTP anonyme](captures/1797262104139_Capture%20d%C3%A9cran%202026-12-14%20135144.png)

![Attaque Ncrack et connexion reussie](captures/1797262104139_Capture%20d%C3%A9cran%202026-12-14%20135730.png)

### Contre-mesures
- Mots de passe robustes, hors dictionnaire
- Limitation des tentatives (Fail2Ban)
- Désactivation des services inutiles
- Authentification par clés SSH / VPN

---

## TP2 — Man-in-the-Middle par ARP Spoofing (Ettercap)

### Objectif
Exploiter l'absence d'authentification du protocole ARP pour s'intercaler entre la victime et la passerelle, et intercepter le trafic.

### Démarche
1. **Lancement de l'attaque** (mode ligne de commande) :
   ```bash
   ettercap -T -q -i eth0 -M arp:remote /192.168.40.131// /192.168.40.2//
   ```

| Option | Rôle |
|--------|------|
| `-T` | Mode texte |
| `-q` | Mode silencieux |
| `-i eth0` | Interface réseau |
| `-M arp:remote` | MITM par ARP Spoofing |

2. **Preuve de l'empoisonnement** : dans la table ARP de la victime, la passerelle `192.168.40.2` pointe désormais vers la **MAC de Kali** (`00:0c:29:55:bc:c5`).

![Table ARP empoisonnee cote victime](captures/1797262061142_Capture%20d%C3%A9cran%202026-12-14%20141057.png)

3. **Activation du routage** sur Kali pour maintenir la connexion de la victime :
   ```bash
   echo 1 > /proc/sys/net/ipv4/ip_forward
   ```
   Le trafic de la victime transite par Kali, visible via les messages **ICMP Redirect** émis par `192.168.40.132` et les paquets `DUP!`.

![Trafic victime transitant par Kali (ICMP Redirect)](captures/1797262061140_Capture%20d%C3%A9cran%202026-12-14%20141419.png)

4. **Arrêt** de l'attaque (touche `q`) : restauration automatique des tables ARP.

### Contre-mesures
- Segmentation réseau / VLAN
- Dynamic ARP Inspection (DAI)
- Chiffrement des communications : HTTPS, SSH, VPN

---

## Conclusion générale
Ces deux TP montrent que la sécurité réseau ne repose pas seulement sur les outils, mais sur une hygiène de configuration rigoureuse : mots de passe forts, services minimisés, segmentation et chiffrement de bout en bout.
