import json
from pathlib import Path
from pymongo import MongoClient, UpdateOne

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["research_db"]

# Chemin du dossier data
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Liste des collections
collections = [
    "institutions",
    "thematiques",
    "revues",
    "chercheurs",
    "publications"
]

# Fonction d'importation
def import_data(collection_name):

    # 1. Déterminer le chemin du fichier
    file_path = DATA_DIR / f"{collection_name}.json"

    # 2. Lire le fichier JSON
    with open(file_path, "r", encoding="utf-8") as fichier:
        data = json.load(fichier)

    # 3. Sélectionner la collection MongoDB
    collection = db[collection_name]

    # 4. Créer un index unique
    collection.create_index("id", unique=True)

    # 5. Préparer les opérations
    operations = []

    for document in data:
        operation = UpdateOne(
            {"id": document["id"]},
            {"$set": document},
            upsert=True
        )

        operations.append(operation)

    # 6. Exécuter les opérations
    if operations:
        collection.bulk_write(operations)

    print(f"{collection_name} : {len(data)} documents traités")


# Exécution du programme
if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("Connexion MongoDB réussie !")

        for name in collections:
            import_data(name)

        print("Importation terminée avec succès !")

    except Exception as e:
        print("Erreur :", e)
        raise

    finally:
        client.close()