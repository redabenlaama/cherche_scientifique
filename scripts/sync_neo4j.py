"""Importer les nœuds et relations du corpus avec python -m scripts.sync_neo4j."""

import os
from pathlib import Path

from config.mongodb import db
from config.neo4j import get_neo4j_driver


CONTRAINTES = Path(__file__).resolve().parents[1] / "neo4j" / "constraints.cypher"
COLLECTIONS = {
    "Institution": ("institutions", ["id", "nom", "ville", "pays"]),
    "Thematique": ("thematiques", ["id", "nom"]),
    "Revue": ("revues", ["id", "nom", "thematique_id"]),
    "Chercheur": ("chercheurs", ["id", "nom", "thematique_id"]),
    "Publication": ("publications", ["id", "titre", "annee", "mots_cles"]),
}
RELATIONS = {
    "AFFILIE_A": ("Chercheur", "Institution"),
    "A_ECRIT": ("Chercheur", "Publication"),
    "TRAITE_DE": ("Publication", "Thematique"),
    "PUBLIE_DANS": ("Publication", "Revue"),
    "CITE": ("Publication", "Publication"),
}


def lire_graphe():
    noeuds = {}
    liens = {nom: set() for nom in RELATIONS}
    for label, (collection, champs) in COLLECTIONS.items():
        noeuds[label] = {}
        for document in db[collection].find({}, {"_id": 0}):
            identifiant = document["id"]
            if identifiant in noeuds[label]:
                raise ValueError(f"Identifiant en double : {label} {identifiant}")
            noeuds[label][identifiant] = {champ: document[champ] for champ in champs}

            if label == "Chercheur":
                liens["AFFILIE_A"].add((identifiant, document["institution_id"]))
            elif label == "Publication":
                liens["TRAITE_DE"].add((identifiant, document["thematique_id"]))
                liens["PUBLIE_DANS"].add((identifiant, document["revue_id"]))
                for auteur in document["auteurs"]:
                    liens["A_ECRIT"].add((auteur["id"], identifiant))
                for reference in document["references"]:
                    liens["CITE"].add((identifiant, reference))

    # Vérifier les extrémités avant toute écriture dans AuraDB.
    for relation, paires in liens.items():
        depart, arrivee = RELATIONS[relation]
        for source, cible in paires:
            if source not in noeuds[depart] or cible not in noeuds[arrivee]:
                raise ValueError(f"Référence introuvable : {source} {relation} {cible}")
    return noeuds, liens


def ecrire_noeuds(tx, label, documents):
    # Les labels proviennent exclusivement de COLLECTIONS.
    resultat = tx.run(f"""
        UNWIND $documents AS doc
        MERGE (n:{label} {{id: doc.id}})
        SET n += doc
    """, documents=documents)
    return resultat.consume().counters.nodes_created


def sync_institutions():
    documents = list(db.institutions.find({}, {"_id": 0}))
    with get_neo4j_driver().session(database=os.getenv("NEO4J_DATABASE")) as session:
        session.execute_write(ecrire_noeuds, "Institution", documents)
    print(f"{len(documents)} institutions synchronisées")


def ecrire_graphe(tx, noeuds, liens):
    # Une seule transaction de données pour éviter un import partiel.
    crees = 0
    relations_creees = 0
    for label, documents in noeuds.items():
        crees += ecrire_noeuds(tx, label, list(documents.values()))

    for relation, paires in liens.items():
        depart, arrivee = RELATIONS[relation]
        resultat = tx.run(f"""
            UNWIND $paires AS paire
            MATCH (a:{depart} {{id: paire[0]}})
            MATCH (b:{arrivee} {{id: paire[1]}})
            MERGE (a)-[:{relation}]->(b)
            RETURN count(*) AS total
        """, paires=sorted(paires))
        if resultat.single(strict=True)["total"] != len(paires):
            raise ValueError(f"Nombre de relations inattendu pour {relation}")
        relations_creees += resultat.consume().counters.relationships_created
    return crees, relations_creees


def main():
    noeuds, liens = lire_graphe()
    with get_neo4j_driver() as driver:
        with driver.session(database=os.getenv("NEO4J_DATABASE")) as session:
            for commande in CONTRAINTES.read_text(encoding="utf-8").split(";"):
                if commande.strip():
                    session.execute_write(lambda tx, q: tx.run(q).consume(), commande.strip())
            crees, relations_creees = session.execute_write(ecrire_graphe, noeuds, liens)

    for nom, groupe in {**noeuds, **liens}.items():
        print(f"{nom} : {len(groupe)}")
    print(f"Créations : {crees} nœuds et {relations_creees} relations.")


if __name__ == "__main__":
    main()
