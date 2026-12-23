import os
from functools import lru_cache

from neo4j import Driver, GraphDatabase


NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")


@lru_cache(maxsize=1)
def get_neo4j_driver() -> Driver:
    if bool(NEO4J_USERNAME) != bool(NEO4J_PASSWORD):
        raise ValueError("Set both NEO4J_USERNAME and NEO4J_PASSWORD, or neither.")

    auth = (NEO4J_USERNAME, NEO4J_PASSWORD) if NEO4J_USERNAME else None
    return GraphDatabase.driver(NEO4J_URI, auth=auth)