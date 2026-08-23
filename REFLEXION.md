# Reponses aux questions de reflexion

## Question 1 — Choix du sujet

Sujet retenu : **A — API de gestion de bibliotheque**. Ce domaine est interessant a
modeliser car il combine plusieurs types de regles metier representatives d'une vraie
API : une contrainte de disponibilite (409 sur emprunt d'un livre indisponible), un
quota par utilisateur (max 3 emprunts actifs), un controle d'acces par role a deux
niveaux (member/staff) et une donnee calculee a la volee (`overdue`) plutot que
stockee. C'est un modele relationnel simple (4 entites, 2 relations 1-N claires) qui
laisse le temps de soigner la validation, l'authentification et les tests plutot que
de complexifier inutilement le schema de donnees.

## Question 2 — Contrat des ressources

| Ressource | URL collection | URL element | Methodes | Code succes |
|---|---|---|---|---|
| Author | `/api/v1/authors` | `/api/v1/authors/<id>` | GET, POST, PUT, DELETE | 200 / 201 / 200 / 204 |
| Author (relation) | `/api/v1/authors/<id>/books` | — | GET | 200 |
| Book | `/api/v1/books` | `/api/v1/books/<id>` | GET, POST, PUT, DELETE | 200 / 201 / 200 / 204 |
| Auth | `/api/v1/auth/register`, `/login`, `/refresh`, `/me` | — | POST, POST, POST, GET | 201 / 200 / 200 / 200 |
| Loan | `/api/v1/loans`, `/api/v1/loans/me` | `/api/v1/loans/<id>/return` | POST, GET, PATCH | 201 / 200 / 200 |

Ecarts au CRUD standard et justification :
- Pas de `DELETE` sur `Loan` : un emprunt est un historique, on ne supprime jamais une
  trace d'emprunt, on la cloture (`PATCH .../return`).
- `PATCH /loans/<id>/return` plutot que `PUT` : on ne modifie qu'un sous-ensemble de
  l'etat (retour), pas la ressource entiere.
- `GET /loans/me` separe de `GET /loans` : la visibilite differe totalement selon le
  role (un membre ne voit que les siens, le staff voit tout), ce sont deux contrats de
  reponse distincts, donc deux routes plutot qu'un parametre cache.
- Pas de `PUT`/`DELETE` sur `/auth/*` : ce ne sont pas des ressources CRUD mais des
  actions (inscription, connexion, rafraichissement).

## Question 3 — Codes d'erreur les plus frequents

| Code | Situation metier |
|---|---|
| 404 | `GET /books/<id>` sur un identifiant qui n'existe pas |
| 409 | `POST /loans` sur un livre deja emprunte (`available=false`), ou quota de 3 emprunts actifs atteint |
| 403 | Un `member` appelle `POST /books` (reserve au `staff`), ou tente de retourner l'emprunt d'un autre utilisateur |
| 401 | Jeton JWT absent, expire ou invalide sur une route protegee ; identifiants invalides sur `/auth/login` |
| 422 | Corps de requete qui echoue a la validation Marshmallow (champ manquant, email mal forme, etc.) |

## Question 4 — Schemas JSON

Reponse d'erreur unique, valable pour toute l'API :

```json
{
  "error": {
    "code": 409,
    "message": "Ce livre n'est pas disponible",
    "details": { }
  }
}
```

Reponse de collection paginee :

```json
{
  "data": [ { "id": 1, "title": "..." } ],
  "meta": {
    "page": 1,
    "per_page": 10,
    "total_items": 42,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

## Question 5 — Modele de donnees et strategie de chargement

Entites et cardinalites :
- `Author 1---N Book` (`Book.author_id` -> `Author.id`)
- `User 1---N Loan` (`Loan.user_id` -> `User.id`)
- `Book 1---N Loan` (`Loan.book_id` -> `Book.id`)

Strategie de chargement :
- `Book.author` : **eager** (`lazy="joined"`). Un livre est presque toujours affiche
  avec le nom de son auteur (liste, fiche, resultat de recherche) ; charger l'auteur
  en une seule requete JOIN evite le probleme classique du N+1 sur `GET /books`.
- `Loan.book` : **eager** (`lazy="joined"`). Meme raisonnement : un emprunt sans le
  titre du livre associe n'a pas de sens pour l'utilisateur, autant le recuperer dans
  la meme requete.
- `Author.books`, `User.loans`, `Book.loans`, `Loan.user` : **lazy** (`lazy="select"`,
  valeur par defaut). Ce sont des collections potentiellement grandes qui ne sont
  necessaires que sur des endpoints specifiques (`/authors/<id>/books`,
  `/loans/me`) ; les charger systematiquement gaspillerait des requetes sur tous les
  autres endpoints qui n'en ont pas besoin.
