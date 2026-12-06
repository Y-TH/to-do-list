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

1. Dans la [Google Cloud Console](https://console.cloud.google.com/apis/credentials),
   créer un identifiant OAuth 2.0 de type "Application Web", avec
   `http://localhost:8001/callback` comme URI de redirection autorisée.
2. Copier `.env.example` vers `.env` et y mettre `GOOGLE_CLIENT_ID` et
   `GOOGLE_CLIENT_SECRET`.
3. Relancer le service, puis ouvrir `http://localhost:8001/login` dans
   un navigateur : après connexion chez Google, la réponse JSON
   contient le jeton.

## Routes

| Route | Ce que ça fait |
|---|---|
| `GET /dev-login?as=<nom>` | Connexion factice, pour développer sans Google |
| `GET /login` | Démarre le flux *authorization code* + PKCE vers Google |
| `GET /callback` | Reçoit Google, émet le JWT |
| `GET /.well-known/jwks.json` | La clé publique, au format JWKS, pour que le service de tâches vérifie les jetons |

Un attribut `role` (`"user"` par défaut) est stocké par utilisateur et
recopié dans chaque jeton ; c'est ce que le service de tâches lit pour
son modèle d'autorisation (voir le README principal).
