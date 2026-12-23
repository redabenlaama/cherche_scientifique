// Dans le shell de Compass, coller le bloc entier, accolades comprises.
// Les identifiants et l'année sont des exemples à adapter au besoin.
{
    const recherche = db.getSiblingDB("research_db");
    const articles = recherche.publications;
    const fiche = { _id: 0, id: 1, titre: 1, annee: 1 };

    // 1. Lister les publications de 2025 en affichant seulement leur fiche courte.
    print("1. Publications de 2025");
    printjson(articles.find({ annee: 2025 }, fiche).toArray());

    // 2. Chercher C001 dans le tableau des auteurs, quelle que soit sa position.
    print("2. Publications du chercheur C001");
    printjson(articles.find({ "auteurs.id": "C001" }, fiche).toArray());

    // 3. Afficher les articles de T001 du plus récent au plus ancien.
    print("3. Publications de la thématique T001");
    printjson(articles.find({ thematique_id: "T001" }, fiche)
        .sort({ annee: -1 }).toArray());

    // 4. Identifier les chercheurs rattachés à I001 et leur spécialité.
    print("4. Chercheurs de l'institution I001");
    printjson(recherche.chercheurs.find(
        { institution_id: "I001" },
        { _id: 0, id: 1, nom: 1, thematique_id: 1 }
    ).sort({ nom: 1, id: 1 }).toArray());

    // 5. Compter les articles de chaque année et trier par ordre chronologique.
    print("5. Publications par année");
    printjson(articles.aggregate([
        { $group: { _id: "$annee", total: { $sum: 1 } } },
        { $sort: { _id: 1 } },
        { $project: { _id: 0, annee: "$_id", total: 1 } }
    ]).toArray());

    // 6. Déplier les auteurs et compter les publications distinctes par chercheur.
    // L'identifiant départage les chercheurs ayant le même nombre d'articles.
    print("6. Les 10 chercheurs les plus productifs");
    printjson(articles.aggregate([
        { $unwind: "$auteurs" },
        { $group: {
            _id: "$auteurs.id",
            nom: { $first: "$auteurs.nom" },
            articles: { $addToSet: "$id" }
        } },
        { $project: { _id: 0, id: "$_id", nom: 1, total: { $size: "$articles" } } },
        { $sort: { total: -1, id: 1 } },
        { $limit: 10 }
    ]).toArray());

    // 7. Partir du catalogue pour inclure aussi les thèmes sans publication.
    // La jointure relie thematiques.id à publications.thematique_id.
    print("7. Nombre de publications par thématique");
    printjson(recherche.thematiques.aggregate([
        { $lookup: {
            from: "publications",
            localField: "id",
            foreignField: "thematique_id",
            as: "articles"
        } },
        { $project: { _id: 0, id: 1, nom: 1, total: { $size: "$articles" } } },
        { $sort: { total: -1, id: 1 } }
    ]).toArray());

    // 8. Calculer en une requête les totaux, le nombre d'auteurs distincts
    // et les cinq articles les plus cités dans le corpus.
    print("8. Indicateurs du tableau de bord");
    printjson(articles.aggregate([
        { $facet: {
            bilan: [
                { $group: {
                    _id: null,
                    publications: { $sum: 1 },
                    citations: { $sum: { $size: "$references" } }
                } },
                { $project: { _id: 0 } }
            ],
            auteursActifs: [
                { $unwind: "$auteurs" },
                { $group: { _id: "$auteurs.id" } },
                { $count: "total" }
            ],
            plusCites: [
                { $unwind: "$references" },
                { $group: { _id: "$references", citations: { $sum: 1 } } },
                { $sort: { citations: -1, _id: 1 } },
                { $limit: 5 },
                { $project: { _id: 0, id: "$_id", citations: 1 } }
            ]
        } }
    ]).toArray());
}
