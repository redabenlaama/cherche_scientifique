"""Comparer l'influence PageRank au nombre de citations reçues."""

import networkx as nx
import pandas as pd

from algorithms.graphes import graphe_citations


def classement(graphe):
    scores = nx.pagerank(graphe, alpha=0.85, tol=1e-12, max_iter=500)
    tableau = pd.DataFrame([
        (identifiant, infos["titre"], infos["annee"], graphe.in_degree(identifiant), scores[identifiant])
        for identifiant, infos in graphe.nodes(data=True)
    ], columns=["id", "titre", "annee", "citations", "pagerank"])

    # Les ex æquo reçoivent le même rang. Un gain positif indique une remontée.
    for critere in ("citations", "pagerank"):
        tableau[f"rang_{critere}"] = tableau[critere].rank(method="min", ascending=False).astype(int)
    tableau["gain"] = tableau["rang_citations"] - tableau["rang_pagerank"]
    return tableau.sort_values(["rang_pagerank", "id"], ignore_index=True)


if __name__ == "__main__":
    resultats = classement(graphe_citations())
    print("Les 10 publications les plus influentes selon PageRank")
    print(resultats.drop(columns="titre").head(10).to_string(index=False))
