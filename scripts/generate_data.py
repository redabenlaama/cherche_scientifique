import json
import random
from collections import defaultdict
from itertools import product
from pathlib import Path

from faker import Faker


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def save_json(filename, data):
    DATA_DIR.mkdir(exist_ok=True)
    with (DATA_DIR / filename).open("w", encoding="utf-8") as fichier:
        json.dump(data, fichier, ensure_ascii=False, indent=4)
        fichier.write("\n")


def generate_institutions():
    fake = Faker("fr_FR")
    # Reproduire les mêmes noms à chaque exécution.
    fake.seed_instance(42)
    villes = [
        ("Casablanca", "Maroc"),
        ("Rabat", "Maroc"),
        ("Fès", "Maroc"),
        ("Marrakech", "Maroc"),
        ("Tanger", "Maroc"),
        ("Lyon", "France"),
        ("Montréal", "Canada"),
        ("Bruxelles", "Belgique"),
        ("Tunis", "Tunisie"),
        ("Dakar", "Sénégal"),
    ]
    institutions = []
    for ville, pays in villes:
        for type_etablissement in ("Université", "Institut", "École supérieure"):
            institutions.append({
                "id": f"I{len(institutions) + 1:03d}",
                "nom": f"{type_etablissement} {fake.unique.last_name()} de {ville}",
                "ville": ville,
                "pays": pays,
            })
    return institutions


def generate_thematiques():
    noms = [
        "Intelligence artificielle", "Machine learning", "Deep learning",
        "Big data", "Cybersécurité", "Cloud computing", "Internet des objets",
        "Robotique", "Blockchain", "Data science", "Réseaux informatiques",
        "Bases de données", "Vision par ordinateur", "Traitement du langage naturel",
        "Génie logiciel", "Informatique quantique", "Systèmes distribués",
        "Réalité virtuelle", "Systèmes embarqués", "Bioinformatique",
    ]
    return [{"id": f"T{i:03d}", "nom": nom} for i, nom in enumerate(noms, 1)]


def generate_revues(thematiques):
    revues = []
    for theme in thematiques:
        for collection in ("Cahiers de recherche", "Études et applications"):
            revues.append({
                "id": f"R{len(revues) + 1:03d}",
                "nom": f"{collection} — {theme['nom']}",
                "thematique_id": theme["id"],
            })
    return revues


def generate_chercheurs(institutions, thematiques):
    fake = Faker("fr_FR")
    fake.seed_instance(43)
    chercheurs = []
    # Répartir les 300 chercheurs entre les 30 institutions et les 20 thèmes.
    affiliations = institutions * 10
    random.shuffle(affiliations)
    for i, institution in enumerate(affiliations):
        theme = thematiques[i % len(thematiques)]
        chercheurs.append({
            "id": f"C{i + 1:03d}",
            "nom": fake.unique.name(),
            "email": f"chercheur{i + 1:03d}@example.org",
            "institution_id": institution["id"],
            "thematique_id": theme["id"],
        })
    return chercheurs


def generate_publications(chercheurs, thematiques, revues):
    equipes = defaultdict(list)
    journaux = defaultdict(list)
    for chercheur in chercheurs:
        equipes[chercheur["thematique_id"]].append(chercheur)
    for revue in revues:
        journaux[revue["thematique_id"]].append(revue["id"])

    axes = [
        "la qualité des données", "la fiabilité des résultats",
        "les coûts de déploiement", "la consommation énergétique",
        "le temps de réponse", "la précision des modèles",
        "la reproductibilité des expériences", "le passage à grande échelle",
        "les effets des données manquantes", "la robustesse aux erreurs",
    ]
    secteurs = ["la santé", "le transport", "l’agriculture", "l’industrie", "l’éducation"]
    publications = []
    for theme in thematiques:
        equipe = equipes[theme["id"]]
        autres = [c for c in chercheurs if c["thematique_id"] != theme["id"]]
        # 10 axes × 5 secteurs = 50 articles distincts par thème.
        sujets = list(product(axes, secteurs))
        random.shuffle(sujets)
        for i, (axe, secteur) in enumerate(sujets):
            principal = equipe[i % len(equipe)]
            partenaires = [c for c in equipe if c != principal]
            auteurs = [principal] + random.sample(partenaires, random.randint(1, 3))
            if random.random() < 0.25:
                auteurs.append(random.choice(autres))

            revue = journaux[theme["id"]][i % len(journaux[theme["id"]])]
            publications.append({
                "id": f"P{len(publications) + 1:04d}",
                "titre": f"{theme['nom']} — {axe.capitalize()} dans {secteur}",
                "annee": 2016 + i // 5,
                "resume": (
                    f"Cette étude compare plusieurs approches du domaine « {theme['nom']} » "
                    f"appliquées à des données issues du secteur suivant : {secteur}. "
                    f"La comparaison porte sur {axe}."
                ),
                "auteurs": [{"id": c["id"], "nom": c["nom"]} for c in auteurs],
                "mots_cles": [theme["nom"], axe, secteur],
                "thematique_id": theme["id"],
                "revue_id": revue,
                "references": [],
            })
    return publications


def generate_citations(publications, total=3000):
    # Les articles de la première année ne peuvent citer aucun article du jeu.
    debut = min(p["annee"] for p in publications)
    sources = [p for p in publications if p["annee"] > debut]
    minimum, reste = divmod(total, len(sources))
    supplement = set(random.sample(range(len(sources)), reste))
    for i, article in enumerate(sources):
        precedents = [p for p in publications if p["annee"] < article["annee"]]
        meme_theme = [p["id"] for p in precedents
                      if p["thematique_id"] == article["thematique_id"]]
        nombre = minimum + int(i in supplement)
        references = random.sample(meme_theme, min(2, nombre, len(meme_theme)))
        disponibles = [p["id"] for p in precedents if p["id"] not in references]
        references.extend(random.sample(disponibles, nombre - len(references)))
        article["references"] = references


if __name__ == "__main__":
    random.seed(42)
    institutions = generate_institutions()
    thematiques = generate_thematiques()
    revues = generate_revues(thematiques)
    chercheurs = generate_chercheurs(institutions, thematiques)
    publications = generate_publications(chercheurs, thematiques, revues)
    generate_citations(publications)

    save_json("institutions.json", institutions)
    save_json("thematiques.json", thematiques)
    save_json("revues.json", revues)
    save_json("chercheurs.json", chercheurs)
    save_json("publications.json", publications)
    citations = sum(len(p["references"]) for p in publications)
    print(f"{len(institutions)} institutions, {len(thematiques)} thématiques, {len(revues)} revues")
    print(f"{len(chercheurs)} chercheurs, {len(publications)} publications, {citations} citations")
