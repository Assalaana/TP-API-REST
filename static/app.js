// app.js
// Le front : il parle à l'API avec fetch(), exactement comme le ferait n'importe quel client HTTP.
//   GET    /api/recettes        -> afficher la liste
//   GET    /api/recettes/3      -> afficher une recette
//   POST   /api/recettes        -> créer
//   PUT    /api/recettes/3      -> modifier
//   DELETE /api/recettes/3      -> supprimer

const API = "/api/recettes";

const liste = document.getElementById("liste");
const vide = document.getElementById("vide");
const message = document.getElementById("message");
const champRecherche = document.getElementById("recherche");
const filtreDifficulte = document.getElementById("filtre-difficulte");

const fenetreDetail = document.getElementById("fenetre-detail");
const fenetreFormulaire = document.getElementById("fenetre-formulaire");
const formulaire = document.getElementById("formulaire");
const erreurFormulaire = document.getElementById("formulaire-erreur");

let recetteOuverte = null;   // la recette affichée dans la fenêtre de détail
let idEnModification = null; // null = on crée, sinon = l'id de la recette qu'on modifie


// ---------- Petits outils ----------

function badge(difficulte) {
  const span = document.createElement("span");
  span.className = `badge badge-${difficulte}`;
  span.textContent = difficulte;
  return span;
}

function lignes(texte) {
  return texte.split("\n").map(l => l.trim()).filter(l => l !== "");
}

function afficherMessage(texte) {
  message.textContent = texte;
  message.hidden = false;
  clearTimeout(afficherMessage.minuteur);
  afficherMessage.minuteur = setTimeout(() => (message.hidden = true), 3000);
}


// ---------- R : lire la liste (GET) ----------

async function chargerRecettes() {
  const parametres = new URLSearchParams();
  if (champRecherche.value) parametres.set("recherche", champRecherche.value);
  if (filtreDifficulte.value) parametres.set("difficulte", filtreDifficulte.value);

  const reponse = await fetch(`${API}?${parametres}`);
  const recettes = await reponse.json();

  liste.replaceChildren();
  vide.hidden = recettes.length > 0;

  for (const recette of recettes) {
    const carte = document.createElement("button");
    carte.className = "carte";

    const titre = document.createElement("h2");
    titre.textContent = recette.nom;

    const infos = document.createElement("p");
    infos.className = "infos";
    infos.append(badge(recette.difficulte), `${recette.temps_minutes} min`);

    const ingredients = document.createElement("p");
    ingredients.className = "ingredients";
    const tous = lignes(recette.ingredients);
    ingredients.textContent = `${tous.length} ingrédients : ${tous.slice(0, 3).join(", ")}${tous.length > 3 ? "…" : ""}`;

    carte.append(titre, infos, ingredients);
    carte.addEventListener("click", () => ouvrirDetail(recette.id));
    liste.append(carte);
  }
}


// ---------- R : lire une recette (GET /id) ----------

async function ouvrirDetail(id) {
  const reponse = await fetch(`${API}/${id}`);
  if (reponse.status === 404) {
    afficherMessage("Cette recette n'existe plus.");
    return chargerRecettes();
  }
  const recette = await reponse.json();
  recetteOuverte = recette;

  document.getElementById("detail-nom").textContent = recette.nom;
  const infos = document.getElementById("detail-infos");
  infos.replaceChildren(badge(recette.difficulte), `${recette.temps_minutes} minutes`);

  const ul = document.getElementById("detail-ingredients");
  ul.replaceChildren(...lignes(recette.ingredients).map(texte => {
    const li = document.createElement("li"); li.textContent = texte; return li;
  }));
  const ol = document.getElementById("detail-etapes");
  ol.replaceChildren(...lignes(recette.etapes).map(texte => {
    const li = document.createElement("li"); li.textContent = texte; return li;
  }));

  fenetreDetail.showModal();
}


// ---------- C et U : le formulaire (POST pour créer, PUT pour modifier) ----------

function ouvrirFormulaire(recette = null) {
  formulaire.reset();
  erreurFormulaire.hidden = true;
  idEnModification = recette ? recette.id : null;
  document.getElementById("formulaire-titre").textContent =
    recette ? "Modifier la recette" : "Nouvelle recette";

  if (recette) {
    for (const champ of ["nom", "temps_minutes", "difficulte", "ingredients", "etapes"]) {
      formulaire.elements[champ].value = recette[champ];
    }
  }
  fenetreFormulaire.showModal();
}

formulaire.addEventListener("submit", async (evenement) => {
  evenement.preventDefault();   // on empêche le navigateur de recharger la page

  const donnees = Object.fromEntries(new FormData(formulaire));
  donnees.temps_minutes = Number(donnees.temps_minutes);

  const creation = idEnModification === null;
  const reponse = await fetch(creation ? API : `${API}/${idEnModification}`, {
    method: creation ? "POST" : "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(donnees),
  });

  if (!reponse.ok) {                                   // 422 (données invalides) ou 404
    const erreur = await reponse.json();
    erreurFormulaire.textContent = Array.isArray(erreur.detail)
      ? "Vérifie les champs : " + erreur.detail.map(e => e.loc.at(-1)).join(", ")
      : erreur.detail;
    erreurFormulaire.hidden = false;
    return;
  }

  fenetreFormulaire.close();
  afficherMessage(creation ? "Recette créée." : "Recette modifiée.");
  await chargerRecettes();
});


// ---------- D : supprimer (DELETE) ----------

document.getElementById("bouton-supprimer").addEventListener("click", async () => {
  if (!confirm(`Supprimer « ${recetteOuverte.nom} » ?`)) return;

  const reponse = await fetch(`${API}/${recetteOuverte.id}`, { method: "DELETE" });
  fenetreDetail.close();
  afficherMessage(reponse.status === 204 ? "Recette supprimée." : "Cette recette n'existait plus.");
  await chargerRecettes();
});


// ---------- Les autres boutons ----------

document.getElementById("bouton-ajouter").addEventListener("click", () => ouvrirFormulaire());
document.getElementById("bouton-modifier").addEventListener("click", () => {
  fenetreDetail.close();
  ouvrirFormulaire(recetteOuverte);
});
document.querySelectorAll("[data-fermer]").forEach(bouton =>
  bouton.addEventListener("click", () => bouton.closest("dialog").close()));

let minuteurRecherche;
champRecherche.addEventListener("input", () => {
  clearTimeout(minuteurRecherche);
  minuteurRecherche = setTimeout(chargerRecettes, 250);   // on attend que l'utilisateur ait fini de taper
});
filtreDifficulte.addEventListener("change", chargerRecettes);

// Au chargement de la page
chargerRecettes();
