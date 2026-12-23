from pymongo import MongoClient

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017")

# Base de données
db = client["research_db"]

# Test de connexion
try:
    client.admin.command("ping")
    print("Connexion MongoDB réussie !")
    print(db.list_collection_names())
except Exception as e:
    print("Erreur :", e)