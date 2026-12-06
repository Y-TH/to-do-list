# Auth service

Le client OAuth 2 de Google pour ce projet. Il connaît les utilisateurs
et leurs droits, et émet un JWT signé (RS256) que le service de tâches
(`../`) vérifie sur chaque requête. Il n'émet rien d'autre : pas
d'`/authorize`, pas de clients enregistrés ; ce n'est pas un vrai
serveur d'autorisation, juste un service qui connecte vos utilisateurs
et signe des jetons pour votre propre API.

## Lancer le service

```bash
pip install -e .
uvicorn main:app --reload --port 8001
```

Au premier démarrage, une paire de clés RSA est générée dans `keys/`
(ignorée par git) et une base `auth.db` est créée.

## Pendant le développement : se connecter sans Google

```bash
curl "http://localhost:8001/dev-login?as=ana"
```

Renvoie un jeton valide pour un utilisateur "ana", sans toucher à
Google. Pratique pour écrire et tester le service de tâches avant
d'avoir configuré la console Google.

## Brancher la vraie connexion Google

1. Aller sur la [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
   (créer un projet si besoin, en haut de la page).
2. **Écran de consentement OAuth** (menu de gauche, "APIs & Services" →
   "OAuth consent screen") : type "External", renseigner un nom d'app
   et un email. Tant que l'app est en statut "Testing", ajouter son
   propre compte Google dans la liste des "Test users", sinon Google
   refuse la connexion.
3. **Identifiants** ("Credentials" → "Create Credentials" → "OAuth
   client ID") : type "Web application", et dans "Authorized redirect
   URIs" mettre exactement `http://localhost:8001/callback`.
4. Copier `.env.example` vers `.env`, y mettre le `Client ID` et le
   `Client secret` affichés par Google (`GOOGLE_CLIENT_ID`,
   `GOOGLE_CLIENT_SECRET`).
5. Relancer le service, puis ouvrir `http://localhost:8001/login` dans
   un **navigateur** (pas curl : il faut l'écran de connexion Google).
   Après connexion, la réponse JSON contient le jeton.
6. Une fois que ça marche : couper `/dev-login` en mettant
   `ENABLE_DEV_LOGIN=false` dans `.env` et en relançant le service
   (la route répond alors 404).

## Routes

| Route | Ce que ça fait |
|---|---|
| `GET /dev-login?as=<nom>` | Connexion factice, désactivable via `ENABLE_DEV_LOGIN=false` |
| `GET /login` | Démarre le flux *authorization code* + PKCE vers Google |
| `GET /callback` | Reçoit Google, émet le JWT |
| `GET /.well-known/jwks.json` | La clé publique, au format JWKS, pour que le service de tâches vérifie les jetons |

Un attribut `role` (`"user"` par défaut) est stocké par utilisateur et
recopié dans chaque jeton ; c'est ce que le service de tâches lit pour
son modèle d'autorisation (voir le README principal). Pour tester le
cas admin, passer un utilisateur existant en admin à la main :

```bash
sqlite3 auth.db "UPDATE users SET role = 'admin' WHERE email = 'ana@dev.local';"
```

(il devra redemander un jeton ensuite : le rôle est lu au moment de
l'émission, pas vérifié à chaque requête contre la base).
