# base_de_donnees.py
# La couche "Entity / Model" du cours : la table, via l'ORM SQLAlchemy.

from pathlib import Path

from sqlalchemy import create_engine, String, Text, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

# La base est le fichier recettes.db, à côté de ce fichier (quel que soit le dossier d'où on lance).
# check_same_thread=False : FastAPI peut utiliser la base depuis plusieurs "fils" en même temps.
FICHIER_BASE = Path(__file__).parent / "recettes.db"
engine = create_engine(f"sqlite:///{FICHIER_BASE}", connect_args={"check_same_thread": False})


class Base(DeclarativeBase):
    pass


# Une classe = une table "recettes", un objet Recette = une ligne
class Recette(Base):
    __tablename__ = "recettes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    ingredients: Mapped[str] = mapped_column(Text)      # un ingrédient par ligne
    etapes: Mapped[str] = mapped_column(Text)           # une étape par ligne
    temps_minutes: Mapped[int]                          # temps de préparation
    difficulte: Mapped[str] = mapped_column(String(10)) # facile, moyenne ou difficile


def get_session():
    """Donne une session à chaque requête, puis la ferme quand la requête est finie."""
    with Session(engine) as session:
        yield session


def creer_tables_et_exemples():
    """Crée la table si elle n'existe pas, et ajoute 3 recettes si elle est vide."""
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        if session.scalar(select(Recette).limit(1)) is None:
            session.add_all([
                Recette(nom="Crêpes", difficulte="facile", temps_minutes=20,
                        ingredients="250 g de farine\n4 œufs\n50 cl de lait\n1 pincée de sel\n50 g de beurre fondu",
                        etapes="Mélanger la farine et le sel\nAjouter les œufs puis le lait petit à petit\nAjouter le beurre fondu\nCuire dans une poêle chaude"),
                Recette(nom="Omelette aux champignons", difficulte="facile", temps_minutes=15,
                        ingredients="3 œufs\n100 g de champignons\n1 noix de beurre\nSel, poivre",
                        etapes="Faire revenir les champignons dans le beurre\nBattre les œufs avec le sel et le poivre\nVerser sur les champignons et cuire 3 minutes"),
                Recette(nom="Couscous aux légumes", difficulte="moyenne", temps_minutes=60,
                        ingredients="300 g de semoule\n2 carottes\n2 courgettes\n1 boîte de pois chiches\n1 oignon\nRas el hanout",
                        etapes="Faire revenir l'oignon\nAjouter les légumes coupés, les épices et de l'eau\nLaisser mijoter 40 minutes\nAjouter les pois chiches\nPréparer la semoule et servir"),
            ])
            session.commit()
