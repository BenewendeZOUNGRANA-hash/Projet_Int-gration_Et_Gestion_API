# Bibliotheque API

API REST Flask pour la gestion d'une bibliotheque universitaire : catalogue de livres,
auteurs, utilisateurs et emprunts. Realisee dans le cadre du projet final du cours
"Conception d'API REST avec Flask" (Sujet A).

## Stack technique

- Flask 3 (application factory + blueprints versionnes `/api/v1`)
- SQLAlchemy + Flask-Migrate (Alembic)
- Marshmallow (validation entrees/sorties)
- Flask-JWT-Extended (access + refresh token)
- Flasgger (documentation OpenAPI / Swagger UI)
- Flask-Limiter (limitation de debit sur `/auth/login`)
- pytest + pytest-cov (tests, couverture >= 70%)
- Gunicorn + Docker / docker-compose (deploiement, Postgres en production)

## Architecture

```
app/
  config.py        # config par environnement (dev/test/prod)
  extensions.py     # instances centralisees (db, jwt, ma, cors, limiter...)
  errors.py         # gestionnaire d'erreurs global -> JSON
  models/           # User, Author, Book, Loan (SQLAlchemy)
  schemas/          # validation/serialisation Marshmallow
  services/         # logique metier (regles, requetes)
  routes/           # blueprints Flask (HTTP uniquement, delegue aux services)
  utils/            # pagination, decorateur de controle de role
tests/              # conftest.py + tests par ressource
migrations/         # migrations Alembic
```

La logique metier (regles d'emprunt, quotas, verifications) vit dans `services/`, pas
dans les routes : les routes se contentent de valider l'entree, appeler le service et
serialiser la sortie.

## Installation locale

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

export FLASK_APP=run.py
flask db upgrade
python run.py
```

L'API est disponible sur `http://localhost:5000`, Swagger UI sur `http://localhost:5000/docs/`.

## Lancer avec Docker

```bash
docker compose up
```

Demarre l'API (Gunicorn) et une base Postgres, applique les migrations automatiquement
au demarrage du conteneur.

## Tests

```bash
pytest --cov=app --cov-report=term-missing
```

29 tests, couverture mesuree ~88% (seuil requis : 70%).

## Comptes de demonstration

Aucun compte n'est preinitialise : creez un compte staff et un compte member via
`POST /api/v1/auth/register` (champ `role`: `member` ou `staff`).

## Parcours de demonstration (curl)

```bash
# 1. Inscription staff
curl -X POST localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"staff@biblio.test","username":"staff1","password":"password123","role":"staff"}'

# 2. Connexion staff
TOKEN_STAFF=$(curl -s -X POST localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"staff@biblio.test","password":"password123"}' | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 3. Creation d'un auteur puis d'un livre (staff uniquement)
AUTHOR_ID=$(curl -s -X POST localhost:5000/api/v1/authors \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN_STAFF" \
  -d '{"name":"Amadou Kourouma"}' | python3 -c "import sys,json;print(json.load(sys.stdin)['id'])")

curl -X POST localhost:5000/api/v1/books \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN_STAFF" \
  -d "{\"title\":\"Les Soleils des independances\",\"isbn\":\"9782020018225\",\"author_id\":$AUTHOR_ID}"

# 4. Inscription + connexion d'un membre
curl -X POST localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"member@biblio.test","username":"member1","password":"password123"}'

TOKEN_MEMBER=$(curl -s -X POST localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"member@biblio.test","password":"password123"}' | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 5. Emprunt (operation metier protegee)
curl -X POST localhost:5000/api/v1/loans \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN_MEMBER" \
  -d '{"book_id":1}'

# 6. Cas d'erreur : un membre ne peut pas creer de livre (403)
curl -X POST localhost:5000/api/v1/books \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN_MEMBER" \
  -d '{"title":"Interdit","isbn":"0000000000","author_id":1}'
```

## Reponses aux questions de reflexion (etapes 0 et 1)

Voir `REFLEXION.md`.
