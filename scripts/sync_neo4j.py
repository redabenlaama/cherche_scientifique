from config.mongodb import db
from config.neo4j import get_neo4j_driver

driver = get_neo4j_driver()

def sync_institutions():

    institutions = list(
        db.institutions.find({}, {"_id": 0})
    )

    with driver.session() as session:
        session.run("""
            UNWIND $institutions AS inst

            MERGE (i:Institution {id: inst.id})

            SET i.nom = inst.nom,
                i.ville = inst.ville,
                i.pays = inst.pays

        """, institutions=institutions).consume()

    print(f"{len(institutions)} institutions synchronisées")


if __name__ == "__main__":
    try:
        sync_institutions()
    finally:
        driver.close()