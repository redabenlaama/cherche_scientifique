/*
Mesures locales sur 1 000 publications, obtenues avec PyMongo.
Premier explain("executionStats") avant et après création des index
Filtre          Résultats   Documents lus   Clés lues   Temps serveur (ms)
annee 2025         100       1000 -> 100     0 -> 100          2 -> 12
T001 avec tri       50       1000 ->  50     0 ->  50          2 -> 13
auteur C001         11       1000 ->  11     0 ->  11          0 ->  9
Les trois plans passent de COLLSCAN à IXSCAN puis FETCH. Pour T001,
l'index composé fournit aussi l'ordre demandé et évite le tri séparé.
Les mêmes identifiants sont retournés avant et après indexation.

Contrôle après 4 tours de chauffe, 30 lectures par méthode en alternance.
Médianes côté client en ms, récupération complète des documents incluse.
Filtre          COLLSCAN forcé ($natural)    Plan automatique avec index
annee 2025               1,424                         1,253
T001 avec tri            1,218                         0,834
auteur C001              1,416                         0,542
Les durées dépendent de la machine et du cache. Le premier explain isolé
ne suffit pas à estimer le temps de réponse habituel.
*/

// Dans mongosh, exécuter ce bloc avant puis après indexes.js.
// Pour reproduire le parcours complet sans supprimer les index, utiliser
// publications.find(filtre).hint({ $natural: 1 }) comme point de comparaison.
{
    const publications = db.getSiblingDB("research_db").publications;

    function mesurer(requete, filtre, tri) {
        const curseur = publications.find(filtre);
        if (tri) {
            curseur.sort(tri);
        }
        const rapport = curseur.explain("executionStats");
        const stats = rapport.executionStats;
        const plan = rapport.queryPlanner.winningPlan;
        printjson({
            requete,
            nReturned: stats.nReturned,
            totalDocsExamined: stats.totalDocsExamined,
            totalKeysExamined: stats.totalKeysExamined,
            executionTimeMillis: stats.executionTimeMillis,
            plan: plan.queryPlan || plan
        });
    }

    mesurer("Année 2025", { annee: 2025 });
    mesurer("Thématique T001 par année décroissante", { thematique_id: "T001" }, { annee: -1 });
    mesurer("Auteur C001", { "auteurs.id": "C001" });
}
