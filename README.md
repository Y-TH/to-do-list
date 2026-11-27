# Todo API

Une petite API REST pour gérer une liste de tâches, faite avec FastAPI. Les tâches sont enregistrées dans une base SQLite (`todos.db`), qui est créée automatiquement au premier lancement.

## Lancer le projet

Il faut Python 3.10 ou plus récent.

```bash
pip install -e .
uvicorn main:app --reload
```

L'API tourne ensuite sur http://localhost:8000.

La documentation interactive est disponible sur http://localhost:8000/docs (on peut y tester toutes les routes directement), et aussi sur http://localhost:8000/redoc.

## Les routes

Une tâche ressemble à ça :

```json
{ "id": 1, "title": "Faire les courses", "completed": false }
```

| Méthode | Route | Ce que ça fait |
|---|---|---|
| GET | `/` | Vérifie que l'API tourne |
| GET | `/todos` | Renvoie toutes les tâches |
| GET | `/todos/{id}` | Renvoie une tâche |
| POST | `/todos` | Crée une tâche |
| PATCH | `/todos/{id}` | Modifie une tâche |
| DELETE | `/todos/{id}` | Supprime une tâche |

Si l'id n'existe pas, l'API répond avec une erreur 404.

### Créer une tâche

On envoie juste un titre (entre 1 et 200 caractères). La tâche est créée avec `completed` à `false`.

```bash
curl -X POST http://localhost:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Réviser les cours"}'
```

### Modifier une tâche

On peut changer le titre, l'état `completed`, ou les deux. Ce qui n'est pas envoyé reste inchangé.

```bash
curl -X PATCH http://localhost:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

### Supprimer une tâche

```bash
curl -X DELETE http://localhost:8000/todos/1
```

La réponse est vide, avec un code 204.

## Les fichiers

- `main.py` : crée l'application et initialise la base au démarrage
- `api.py` : les routes `/todos`
- `db.py` : les requêtes SQLite
- `openapi.yaml` : la spécification de l'API, aussi servie sur `/openapi.yaml`
