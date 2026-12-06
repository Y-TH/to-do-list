# Todo API

Deux services, pour le lab 2 du cours d'architecture microservices.

- **`./` (ce dossier) : le service de tâches.** L'API REST du jour 1, à
  laquelle s'ajoute une exigence : chaque requête doit porter un JWT
  valide, et chaque tâche appartient à l'utilisateur nommé dans ce
  jeton.
- **`auth-service/` : le service d'authentification.** Un client
  OAuth 2 de Google qui connecte les utilisateurs et émet ces JWT. Voir
  [`auth-service/README.md`](auth-service/README.md) pour le détail.

Les tâches sont toujours enregistrées dans une base SQLite
(`todos.db`), créée automatiquement au premier lancement.

## Lancer le projet

Il faut Python 3.10 ou plus récent, et les deux services, chacun dans
son terminal :

```bash
# terminal 1 : le service d'authentification
cd auth-service
pip install -e .
uvicorn main:app --reload --port 8001

# terminal 2 : le service de tâches
pip install -e .
uvicorn main:app --reload --port 8000
```

Le service de tâches tourne sur http://localhost:8000, et va chercher
la clé publique du service d'authentification sur
http://localhost:8001 pour vérifier les jetons (configurable par les
variables d'environnement `AUTH_JWKS_URL`, `AUTH_ISSUER`,
`AUTH_AUDIENCE` dans `config.py`, à garder cohérentes des deux côtés).

La documentation interactive reste sur http://localhost:8000/docs et
http://localhost:8000/redoc (bouton "Authorize" en haut à droite pour
coller un jeton Bearer).

## Se procurer un jeton

Le plus simple, sans configurer Google : la connexion factice du
service d'authentification.

```bash
curl "http://localhost:8001/dev-login?as=ana"
# {"access_token": "eyJ…", "token_type": "Bearer", "expires_in": 900}
```

Ou, une fois Google configuré (voir `auth-service/README.md`), ouvrir
`http://localhost:8001/login` dans un navigateur.

## Les routes

Une tâche ressemble maintenant à ça :

```json
{ "id": 1, "title": "Faire les courses", "completed": false, "user_id": "1" }
```

| Méthode | Route | Ce que ça fait |
|---|---|---|
| GET | `/` | Vérifie que l'API tourne (pas d'authentification) |
| GET | `/todos` | Renvoie les tâches de l'utilisateur courant |
| GET | `/todos/{id}` | Renvoie une tâche, si elle lui appartient |
| POST | `/todos` | Crée une tâche pour l'utilisateur courant |
| PATCH | `/todos/{id}` | Modifie une tâche, si elle lui appartient |
| DELETE | `/todos/{id}` | Supprime une tâche, si elle lui appartient |
| GET | `/todos/events` | Flux SSE des events de ses propres tâches |

Toutes les routes `/todos` exigent désormais un en-tête
`Authorization: Bearer <jeton>` :

```bash
TOKEN=$(curl -s "http://localhost:8001/dev-login?as=ana" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl http://localhost:8000/todos \
  -H "Authorization: Bearer $TOKEN"

curl -X POST http://localhost:8000/todos \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Réviser les cours"}'
```

Sans jeton, ou avec un jeton invalide/expiré : `401 Unauthorized`.
Avec un jeton valide mais pour une tâche d'un autre utilisateur :
`404 Not Found` (on ne distingue pas "n'existe pas" de "n'est pas à
vous", pour ne rien révéler sur ce que possèdent les autres).

### Modèle d'autorisation

Modèle simple, qui mélange deux approches vues en cours :

- **Propriété (façon ABAC)** : par défaut, un utilisateur ne voit et ne
  modifie que les tâches dont il est le créateur (`task.user_id ==
  token.sub`). C'est la règle appliquée partout, par défaut.
- **Rôle (RBAC)**, en dérogation : un utilisateur dont le jeton porte
  `"role": "admin"` passe au-dessus de la règle de propriété — il peut
  lister toutes les tâches (`GET /todos?all=true`), et lire/modifier/
  supprimer la tâche de n'importe qui. Le rôle vient du service
  d'authentification (colonne `role` de sa table `users`), pas d'un
  paramètre de la requête.

### Flux d'événements (SSE)

`GET /todos/events` reste ouvert et pousse un événement à chaque
`task.created`, `task.updated` ou `task.deleted` sur les tâches de
l'utilisateur. `EventSource` (l'API du navigateur pour le SSE) ne peut
pas poser de header, donc ici le jeton passe en query string :

```bash
curl -N "http://localhost:8000/todos/events?access_token=$TOKEN"
```

Puis, dans un autre terminal, crée/modifie/supprime une tâche avec ce
même jeton : l'événement correspondant doit apparaître dans le flux.
Le jeton en query string finit dans les logs/l'historique — acceptable
ici vu sa courte durée de vie (15 min), mais à garder en tête.

Limite connue : en cas de coupure, rien n'est rejoué (pas de buffer
d'événements côté serveur) — le client doit recharger `GET /todos`
pour rattraper l'état, puis se réabonner.

## Les fichiers

- `main.py` : crée l'application et initialise la base au démarrage
- `api.py` : les routes `/todos`, maintenant dépendantes de l'utilisateur courant
- `auth.py` : vérifie le JWT (signature via la JWKS du service d'auth, `iss`, `aud`, `exp`)
- `config.py` : où trouver le service d'authentification
- `db.py` : les requêtes SQLite, filtrées par `user_id`
- `events.py` : pub/sub en mémoire pour le flux `/todos/events`
- `openapi.yaml` : la spécification de l'API, aussi servie sur `/openapi.yaml`
- `auth-service/` : le second service, voir son propre README
