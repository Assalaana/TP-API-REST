# API Recettes

Un **CRUD** de recettes de cuisine : une API REST faite avec **FastAPI** et **SQLAlchemy** (base SQLite), et une page web en HTML/CSS/JavaScript qui l'utilise.

## Lancer le projet

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Puis ouvrir :
- **http://127.0.0.1:8000** : la page web ;
- **http://127.0.0.1:8000/docs** : la documentation de l'API, générée automatiquement par FastAPI, où l'on peut tester chaque route.

Au premier lancement, la base `recettes.db` est créée avec 3 recettes d'exemple.

## Les routes

| Méthode | URL | Action | Réponse |
|---|---|---|---|
| `GET` | `/api/recettes` | lister les recettes (filtres facultatifs : `?recherche=crêpe&difficulte=facile`) | `200` |
| `GET` | `/api/recettes/{id}` | lire une recette | `200`, ou `404` |
| `POST` | `/api/recettes` | créer une recette | `201` + header `Location`, ou `422` si les données sont invalides |
| `PUT` | `/api/recettes/{id}` | modifier une recette | `200`, `404` ou `422` |
| `DELETE` | `/api/recettes/{id}` | supprimer une recette | `204` (pas de body), ou `404` |

Exemple de recette (JSON) :

```json
{
  "nom": "Crêpes",
  "ingredients": "250 g de farine\n4 œufs\n50 cl de lait",
  "etapes": "Mélanger\nCuire",
  "temps_minutes": 20,
  "difficulte": "facile"
}
```

`difficulte` accepte seulement `facile`, `moyenne` ou `difficile`, et `temps_minutes` doit être entre 1 et 1440.

## Les fichiers, par couche (comme dans le cours)

| Fichier | Couche | Rôle |
|---|---|---|
| `main.py` | Router + Controller | quelle URL + quelle méthode → quel code ; renvoie le bon status code |
| `schemas.py` | Serializer / DTO | valide le JSON reçu, formate le JSON renvoyé (Pydantic) |
| `base_de_donnees.py` | Entity / Model | la table `recettes`, via l'ORM SQLAlchemy |
| `static/` | Front | la page web (`index.html`, `style.css`, `app.js`) qui appelle l'API avec `fetch()` |
