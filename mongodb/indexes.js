// Exécuter après la première mesure avec performance.js.
{
    const publications = db.getSiblingDB("research_db").publications;
    publications.createIndex({ annee: 1 });
    publications.createIndex({ thematique_id: 1, annee: -1 });
    publications.createIndex({ "auteurs.id": 1 });
    printjson(publications.getIndexes());
}
