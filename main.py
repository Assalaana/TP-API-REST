# main.py
# Les couches "Router + Controller" du cours : quelle URL + quelle méthode -> quel code.
#
# Lancer le serveur :   uvicorn main:app --reload
# Puis ouvrir         :   http://127.0.0.1:8000        (la page web)
#                         http://127.0.0.1:8000/docs   (la doc de l'API, pour tester chaque route)

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session

from base_de_donnees import Recette, get_session, creer_tables_et_exemples
from schemas import RecetteEntree, RecetteSortie


# Au démarrage du serveur : on crée la table (et 3 recettes d'exemple si elle est vide)
@asynccontextmanager
async def demarrage(app):
    creer_tables_et_exemples()
    yield


app = FastAPI(title="API Recettes", description="Un CRUD de recettes de cuisine", lifespan=demarrage)


def trouver_recette(session, recette_id):
    """Renvoie la recette, ou une erreur 404 si elle n'existe pas."""
    recette = session.get(Recette, recette_id)
    if recette is None:
        raise HTTPException(status_code=404, detail=f"Recette {recette_id} introuvable")
    return recette


# ------------------------------------------------------------------
# R : LIRE la liste            GET /api/recettes        -> 200
#     avec filtres facultatifs : /api/recettes?recherche=crêpe&difficulte=facile
# ------------------------------------------------------------------
@app.get("/api/recettes", response_model=list[RecetteSortie])
def lister_recettes(recherche: str | None = None, difficulte: str | None = None,
                    session: Session = Depends(get_session)):
    requete = select(Recette).order_by(Recette.nom)
    if recherche:
        requete = requete.where(Recette.nom.ilike(f"%{recherche}%"))
    if difficulte:
        requete = requete.where(Recette.difficulte == difficulte)
    return session.scalars(requete).all()


# ------------------------------------------------------------------
# R : LIRE une recette         GET /api/recettes/3      -> 200, ou 404
# ------------------------------------------------------------------
@app.get("/api/recettes/{recette_id}", response_model=RecetteSortie)
def lire_recette(recette_id: int, session: Session = Depends(get_session)):
    return trouver_recette(session, recette_id)


# ------------------------------------------------------------------
# C : CRÉER                    POST /api/recettes       -> 201 + header Location
# ------------------------------------------------------------------
@app.post("/api/recettes", response_model=RecetteSortie, status_code=status.HTTP_201_CREATED)
def creer_recette(donnees: RecetteEntree, response: Response,
                  session: Session = Depends(get_session)):
    recette = Recette(**donnees.model_dump())      # le JSON validé devient un objet Recette
    session.add(recette)
    session.commit()                               # INSERT ; la base donne un id à la recette
    response.headers["Location"] = f"/api/recettes/{recette.id}"
    return recette


# ------------------------------------------------------------------
# U : MODIFIER                 PUT /api/recettes/3      -> 200, ou 404
# ------------------------------------------------------------------
@app.put("/api/recettes/{recette_id}", response_model=RecetteSortie)
def modifier_recette(recette_id: int, donnees: RecetteEntree,
                     session: Session = Depends(get_session)):
    recette = trouver_recette(session, recette_id)
    for champ, valeur in donnees.model_dump().items():   # on remplace chaque champ
        setattr(recette, champ, valeur)
    session.commit()                                      # UPDATE
    return recette


# ------------------------------------------------------------------
# D : SUPPRIMER                DELETE /api/recettes/3   -> 204 (pas de body), ou 404
# ------------------------------------------------------------------
@app.delete("/api/recettes/{recette_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_recette(recette_id: int, session: Session = Depends(get_session)):
    recette = trouver_recette(session, recette_id)
    session.delete(recette)
    session.commit()                                      # DELETE
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ------------------------------------------------------------------
# LE FRONT : la page web, servie par le même serveur
# ------------------------------------------------------------------
DOSSIER_STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=DOSSIER_STATIC), name="static")


@app.get("/", include_in_schema=False)
def page_accueil():
    return FileResponse(DOSSIER_STATIC / "index.html")
