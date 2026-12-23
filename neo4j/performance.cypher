// Exécuter chaque PROFILE avant puis après indexes.cypher.
// Vérifier que les index sont ONLINE avant le second passage.
// Le retour des identifiants permet de comparer les résultats sans dépendre de leur ordre.
//
// Mesures AuraDB sur le corpus de 1 391 nœuds et 8 555 relations.
// DB Hits = somme des accès logiques de tous les opérateurs du plan.
// Filtre                  Lignes    DB Hits avant    DB Hits après
// Année 2025                 100             2101              201
// Titre exact                  1             2002                3
// Nom du chercheur             1              602                3
// Pays Maroc                  16               79               33
// Nom de la thématique         1               42                3
//
// Les cinq plans passent de NodeByLabelScan + Filter à NodeIndexSeek.
// Les identifiants retournés sont identiques avant et après indexation.
// Le gain est moindre pour le pays, car 16 des 31 institutions correspondent.
// Les DB Hits mesurent le travail du moteur, pas le temps de réponse réseau.
// Sur une base déjà indexée, rejouer ce fichier donne les plans actuels.

// 1. Publications d'une année.
PROFILE MATCH (p:Publication)
WHERE p.annee = 2025
RETURN p.id AS id;

// 2. Recherche par titre exact.
PROFILE MATCH (p:Publication)
WHERE p.titre = 'Intelligence artificielle — La qualité des données dans la santé'
RETURN p.id AS id;

// 3. Recherche d'un chercheur par nom complet.
PROFILE MATCH (c:Chercheur)
WHERE c.nom = 'Guy Grenier'
RETURN c.id AS id;

// 4. Institutions situées au Maroc.
PROFILE MATCH (i:Institution)
WHERE i.pays = 'Maroc'
RETURN i.id AS id;

// 5. Recherche par nom de thématique.
PROFILE MATCH (t:Thematique)
WHERE t.nom = 'Intelligence artificielle'
RETURN t.id AS id;
