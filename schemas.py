# schemas.py
# La couche "Serializer / DTO" du cours :
#   - en ENTRÉE, elle vérifie que le JSON envoyé est correct (sinon : erreur 422) ;
#   - en SORTIE, elle transforme l'objet Python en JSON.

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


# Ce que le client ENVOIE pour créer ou modifier une recette (pas d'id : c'est la base qui le donne)
class RecetteEntree(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    ingredients: str = Field(min_length=1)
    etapes: str = Field(min_length=1)
    temps_minutes: int = Field(gt=0, le=1440)                # entre 1 minute et 24 heures
    difficulte: Literal["facile", "moyenne", "difficile"]    # seulement ces 3 valeurs


# Ce que l'API RENVOIE : la même chose + l'id
class RecetteSortie(RecetteEntree):
    id: int

    # permet de construire ce schéma directement à partir d'un objet SQLAlchemy Recette
    model_config = ConfigDict(from_attributes=True)
