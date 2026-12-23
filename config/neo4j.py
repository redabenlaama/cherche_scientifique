import os
from functools import lru_cache
from pathlib import Path

import certifi
from dotenv import load_dotenv
from neo4j import Driver, GraphDatabase


load_dotenv(Path(__file__).resolve().parents[1] / ".env", interpolate=False)
NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")


@lru_cache(maxsize=1)
def get_neo4j_driver() -> Driver:
    if not NEO4J_URI:
        raise ValueError("Renseignez NEO4J_URI dans .env avec l’adresse de votre instance AuraDB.")
    if NEO4J_URI.startswith("neo4j+s://") and not (NEO4J_USERNAME and NEO4J_PASSWORD):
        raise ValueError("Renseignez NEO4J_USERNAME et NEO4J_PASSWORD dans .env pour AuraDB.")
    if bool(NEO4J_USERNAME) != bool(NEO4J_PASSWORD):
        raise ValueError("Set both NEO4J_USERNAME and NEO4J_PASSWORD, or neither.")

    # Compléter les certificats Windows pour vérifier la chaîne TLS d'AuraDB.
    if NEO4J_URI.startswith("neo4j+s://"):
        os.environ.setdefault("SSL_CERT_FILE", certifi.where())

    auth = (NEO4J_USERNAME, NEO4J_PASSWORD) if NEO4J_USERNAME else None
    return GraphDatabase.driver(NEO4J_URI, auth=auth)


if __name__ == "__main__":
    with get_neo4j_driver() as driver:
        driver.verify_connectivity()
        print("Connexion Neo4j réussie.")
