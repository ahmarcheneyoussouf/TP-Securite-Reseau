# TP Sécurité Réseau — Sécurité audiovisuelle (ESMT)

**Étudiant :** Ibrahim YOUSSOUF — M2PTM, ESMT Dakar

Série de travaux pratiques de sécurité réseau réalisés en environnement virtualisé contrôlé (VMware Workstation), à des fins **strictement éducatives**.

## Sommaire
- [TP1 — Force brute FTP (Ncrack)](#tp1--attaque-par-force-brute-ncrack-sur-ftp)
- [TP2 — MITM / ARP Spoofing (Ettercap)](#tp2--man-in-the-middle-par-arp-spoofing-ettercap)
- [TP3 — Force brute SIP (svcrack / SIPVicious)](#tp3--attaque-par-force-brute-sip-svcrack--sipvicious)
- [TP4 — PSAD : détection et blocage de scan de ports](#tp4--psad--détection-et-blocage-de-scan-de-ports-défense)

## Architecture de test

| Rôle | Machine | Adresse IP | Adresse MAC |
|------|---------|------------|-------------|
| Attaquant | Kali | 192.168.40.132 | 00:0c:29:55:bc:c5 |
| Victime / Défenseur | Ubuntu | 192.168.40.131 | 00:0c:29:6b:42:0f |
| Passerelle | NAT | 192.168.40.2 | 00:50:56:f9:09:aa |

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
| `--user ftpuser` | Utilisateur ciblé |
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

## TP3 — Attaque par force brute SIP (svcrack / SIPVicious)

### Objectif
Tester la robustesse d'un compte **SIP** (VoIP / IPTV) face à une attaque par force brute, avec l'outil `svcrack` de la suite **SIPVicious**.

### Démarche
1. **Serveur SIP Asterisk** sur Ubuntu avec un compte à mot de passe faible, dans `/etc/asterisk/sip.conf` :
   ```ini
   [1000]
   type=friend
   username=1000
   secret=1000
   context=users
   host=dynamic
   ```

2. **Plan de numérotation** dans `/etc/asterisk/extensions.conf` :
   ```ini
   [users]
   exten => _1XXX,1,Dial(SIP/${EXTEN})
   ```

3. **Installation de SIPVicious** côté attaquant (Kali) :
   ```bash
   sudo apt install -y sipvicious
   ```

4. **Attaque svcrack** par dictionnaire :
   ```bash
   svcrack -u 1000 -d wordlist.txt udp://192.168.40.131:5060
   ```

| Option | Rôle |
|--------|------|
| `-u 1000` | Extension SIP ciblée |
| `-d wordlist.txt` | Dictionnaire de mots de passe |
| `udp://192.168.40.131:5060` | Serveur SIP et port (SIP = UDP 5060) |

### Résultat
Mot de passe de l'extension **1000** retrouvé : **`1000`**.

![Resultat svcrack - identifiants SIP casses](captures/Capture%20d'%C3%A9cran%202026-12-17%20132858.png)

### Contre-mesures
- Mots de passe SIP longs et complexes (jamais égaux au numéro d'extension)
- `alwaysauthreject=yes` dans `sip.conf` (ne révèle pas si une extension existe)
- Fail2Ban sur Asterisk pour bloquer les tentatives répétées
- Restriction par IP (`permit` / `deny`) et chiffrement TLS / SRTP

---

## TP4 — PSAD : détection et blocage de scan de ports (défense)

> Contrairement aux TP1 à TP3 (offensifs), ce TP est **défensif** : on met en place une contre-mesure qui détecte et bloque automatiquement les scans de ports.

### Objectif
Mettre en place **PSAD** (*Port Scan Attack Detector*) côté Ubuntu pour **détecter** les scans `nmap` et **bloquer automatiquement** l'IP de l'attaquant via le pare-feu.

### Démarche
1. **Installation de PSAD** sur Ubuntu :
   ```bash
   sudo apt install -y psad
   ```

![Installation de PSAD](captures/Installation%20de%20PSAD.png)

2. **Journalisation iptables** (PSAD analyse les journaux du pare-feu) :
   ```bash
   sudo iptables -A INPUT -j LOG
   sudo iptables -A FORWARD -j LOG
   ```

3. **Configuration du blocage automatique** dans `/etc/psad/psad.conf` :
   ```
   ENABLE_AUTO_IDS            Y;
   AUTO_IDS_DANGER_LEVEL      1;
   IPTABLES_BLOCK_METHOD      Y;
   ```

![Activation du blocage automatique dans psad.conf](captures/Activer%20le%20blocage%20automatique%20dans%20psad.conf%20et%20redemarage.png)

4. **Scan depuis Kali** (l'attaquant) :
   ```bash
   nmap -sS -p 1-1000 192.168.40.131
   ```

![Scan nmap depuis Kali](captures/un%20scan%20assez%20large%20pour%20monter%20le%20niveau%20de%20danger.png)

5. **Détection + blocage** : PSAD repère le scan, attribue un **niveau de danger**, puis insère automatiquement une règle **DROP** dans les chaînes `PSAD_BLOCK_*` d'iptables visant l'IP de Kali.

![Kali bloque automatiquement par PSAD](captures/v%C3%A9rifie%20que%20Kali%20est%20bloqu%C3%A9.png)

### Résultat
L'attaquant `192.168.40.132` est **automatiquement bloqué** : les scans suivants renvoient `1000 filtered ports` et le ping affiche `100% packet loss`.

![Acces de l'attaquant coupe](captures/prouve%20que%20l'acc%C3%A8s%20est%20coup%C3%A9.png)

### Principe
PSAD lit en continu les journaux du pare-feu, repère le comportement typique d'un scan (beaucoup de ports sondés en peu de temps), calcule un niveau de danger et, au-delà du seuil configuré, bloque la source via iptables.

### Bonnes pratiques
- Détection d'intrusion (PSAD, Snort, Suricata)
- Blocage automatique des sources malveillantes
- Journalisation et supervision du pare-feu
- Réduction de la surface d'attaque (services inutiles désactivés)

---

## Conclusion générale
Ces travaux pratiques couvrent à la fois l'**offensive** (force brute FTP et SIP, MITM) et la **défense** (détection et blocage de scans). Ils montrent que la sécurité réseau ne repose pas uniquement sur des outils, mais sur une hygiène de configuration rigoureuse : mots de passe forts, services minimisés, segmentation, chiffrement de bout en bout et supervision active du réseau.
