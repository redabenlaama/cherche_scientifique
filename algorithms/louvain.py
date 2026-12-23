"""Détecter les communautés à partir des co-publications pondérées."""

from collections import Counter

import networkx as nx

from algorithms.graphes import graphe_collaborations


def detecter_communautes(graphe):
    if graphe.number_of_edges() == 0:
        groupes = [{auteur} for auteur in graphe]
        modularite = None
    else:
        groupes = nx.community.louvain_communities(graphe, weight="weight", seed=42)
        modularite = nx.community.modularity(graphe, groupes, weight="weight")

    resultats = []
    groupes.sort(key=lambda groupe: (-len(groupe), min(groupe)))
    for numero, groupe in enumerate(groupes, start=1):
        # Un chercheur compte une seule fois par thème, quel que soit son volume.
        frequences = Counter(
            theme for auteur in groupe for theme in graphe.nodes[auteur]["themes"]
        )
        dominants = []
        if frequences:
            maximum = max(frequences.values())
            dominants = sorted(t for t, n in frequences.items() if n == maximum)
        resultats.append({
            "communaute": numero,
            "effectif": len(groupe),
            "membres": sorted(groupe),
            "themes_dominants": dominants,
        })
    return resultats, modularite


if __name__ == "__main__":
    groupes, score = detecter_communautes(graphe_collaborations())
    print(f"{len(groupes)} communautés")
    if score is not None:
        print(f"Modularité pondérée : {score:.4f}")
    for groupe in groupes:
        themes = ", ".join(groupe["themes_dominants"]) or "Sans thématique"
        print(f"Groupe {groupe['communaute']} | {groupe['effectif']} chercheurs | {themes}")
