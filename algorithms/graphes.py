"""Projections en mémoire des données Neo4j, en lecture seule."""

import os
from itertools import combinations

import networkx as nx

from config.neo4j import get_neo4j_driver


def lire_cypher(requete):
    driver = get_neo4j_driver()
    records, _, _ = driver.execute_query(
        requete, database_=os.getenv("NEO4J_DATABASE"), routing_="r"
    )
    return records


def graphe_citations():
    # Conserver aussi les articles qui ne citent aucune autre publication.
    articles = lire_cypher("""
        MATCH (p:Publication)
        OPTIONAL MATCH (p)-[:CITE]->(ref:Publication)
        RETURN p.id AS id, p.titre AS titre, p.annee AS annee,
               collect(DISTINCT ref.id) AS references
        ORDER BY id
    """)
    graphe = nx.DiGraph()
    for article in articles:
        source = article["id"]
        graphe.add_node(source, titre=article["titre"], annee=article["annee"])
        for cible in sorted(article["references"]):
            graphe.add_edge(source, cible)
    return graphe


def graphe_collaborations():
    chercheurs = lire_cypher("MATCH (c:Chercheur) RETURN c.id AS id, c.nom AS nom ORDER BY id")
    articles = lire_cypher("""
        MATCH (p:Publication)<-[:A_ECRIT]-(c:Chercheur)
        OPTIONAL MATCH (p)-[:TRAITE_DE]->(t:Thematique)
        RETURN p.id AS id, collect(DISTINCT c.id) AS auteurs,
               collect(DISTINCT t.nom) AS themes
        ORDER BY id
    """)
    graphe = nx.Graph()
    for chercheur in chercheurs:
        graphe.add_node(chercheur["id"], nom=chercheur["nom"], themes=set())

    for article in articles:
        auteurs = sorted(article["auteurs"])
        for auteur in auteurs:
            graphe.nodes[auteur]["themes"].update(article["themes"])
        # Chaque article ajoute une unité au poids de chaque paire de co-auteurs.
        for a, b in combinations(auteurs, 2):
            if not graphe.has_edge(a, b):
                graphe.add_edge(a, b, weight=0)
            graphe[a][b]["weight"] += 1
    return graphe
