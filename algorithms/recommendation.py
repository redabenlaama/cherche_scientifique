"""Proposer de nouveaux co-auteurs selon les thèmes de leurs publications."""

import argparse

from algorithms.graphes import graphe_collaborations


def recommander(graphe, chercheur, limite=10):
    if chercheur not in graphe:
        raise ValueError(f"Chercheur inconnu : {chercheur}")
    if limite < 0:
        raise ValueError("La limite doit être positive ou nulle.")
    themes = graphe.nodes[chercheur]["themes"]
    candidats = []
    for identifiant, profil in graphe.nodes(data=True):
        if identifiant == chercheur or graphe.has_edge(chercheur, identifiant):
            continue
        communs = themes & profil["themes"]
        if not communs:
            continue
        union = themes | profil["themes"]
        candidats.append({
            "id": identifiant,
            "nom": profil["nom"],
            "jaccard": len(communs) / len(union),
            "themes_communs": sorted(communs),
            "total_themes": len(union),
        })
    candidats.sort(key=lambda c: (-c["jaccard"], c["id"]))
    return candidats[:limite]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chercheur", nargs="?", default="C001")
    args = parser.parse_args()
    graphe = graphe_collaborations()
    if args.chercheur not in graphe:
        parser.error(f"Chercheur inconnu : {args.chercheur}")
    propositions = recommander(graphe, args.chercheur)
    print(f"Collaborations proposées pour {graphe.nodes[args.chercheur]['nom']} ({args.chercheur})")
    if not propositions:
        print("Aucun nouveau co-auteur avec une thématique commune.")
    for candidat in propositions:
        themes = ", ".join(candidat["themes_communs"])
        print(f"{candidat['id']} | {candidat['nom']} | {candidat['jaccard']:.1%} | {themes}")
