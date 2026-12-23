// Dans Neo4j Query, exécuter séparément chaque bloc terminé par un point-virgule.
// Les identifiants C001, C005 et P0050 sont des exemples du corpus.

// 1. Afficher les chercheurs et leurs institutions.
// OPTIONAL MATCH conserve les chercheurs sans affiliation connue.
MATCH (c:Chercheur)
OPTIONAL MATCH (c)-[:AFFILIE_A]->(i:Institution)
RETURN c.id AS id, c.nom AS chercheur, i.nom AS institution, i.pays AS pays
ORDER BY id;

// 2. Lister les publications de C001, les plus récentes en premier.
MATCH (c:Chercheur {id: 'C001'})-[:A_ECRIT]->(p:Publication)
RETURN c.nom AS auteur, p.id AS id, p.titre AS titre, p.annee AS annee
ORDER BY annee DESC, id;

// 3. Classer les dix chercheurs les plus productifs par nombre d'articles distincts.
MATCH (c:Chercheur)-[:A_ECRIT]->(p:Publication)
RETURN c.id AS id, c.nom AS chercheur, count(DISTINCT p) AS publications
ORDER BY publications DESC, id
LIMIT 10;

// 4. Classer les dix articles les plus cités dans le corpus.
// La flèche pointe vers l'article qui reçoit la citation.
MATCH (source:Publication)-[:CITE]->(p:Publication)
RETURN p.id AS id, p.titre AS titre, count(DISTINCT source) AS citations
ORDER BY citations DESC, id
LIMIT 10;

// 5. Trouver les dix binômes ayant le plus publié ensemble.
// L'ordre des identifiants évite de compter aussi le binôme inverse.
MATCH (a:Chercheur)-[:A_ECRIT]->(p:Publication)<-[:A_ECRIT]-(b:Chercheur)
WHERE a.id < b.id
RETURN a.id AS id1, a.nom AS auteur1, b.id AS id2, b.nom AS auteur2,
       count(DISTINCT p) AS articlesCommuns
ORDER BY articlesCommuns DESC, id1, id2
LIMIT 10;

// 6. Compter les publications par thématique, y compris les thèmes sans article.
MATCH (t:Thematique)
OPTIONAL MATCH (p:Publication)-[:TRAITE_DE]->(t)
RETURN t.id AS id, t.nom AS theme, count(DISTINCT p) AS publications
ORDER BY publications DESC, id;

// 7. Identifier les collaborations entre institutions distinctes.
// Un article commun compte une fois même si plusieurs auteurs ont la même affiliation.
MATCH (i:Institution)<-[:AFFILIE_A]-(a:Chercheur)-[:A_ECRIT]->(p:Publication)
      <-[:A_ECRIT]-(b:Chercheur)-[:AFFILIE_A]->(j:Institution)
WHERE i.id < j.id
RETURN i.id AS id1, i.nom AS institution1, j.id AS id2, j.nom AS institution2,
       count(DISTINCT p) AS articlesCommuns
ORDER BY articlesCommuns DESC, id1, id2;

// 8. Visualiser les chemins de deux ou trois citations à partir de P0050.
// Plusieurs chemins peuvent aboutir au même article.
MATCH chemin = (p:Publication {id: 'P0050'})-[:CITE*2..3]->(cible:Publication)
RETURN chemin, length(chemin) AS sauts, cible.id AS destination
ORDER BY sauts, destination;

// 9. Trouver un plus court chemin de collaboration entre C001 et C005.
// Deux relations A_ECRIT relient deux co-auteurs via leur article commun.
MATCH (a:Chercheur {id: 'C001'}), (b:Chercheur {id: 'C005'})
MATCH chemin = shortestPath((a)-[:A_ECRIT*]-(b))
RETURN chemin, length(chemin) / 2 AS collaborations;

// 10. Proposer à C001 jusqu'à dix chercheurs avec qui il n'a jamais publié dans le corpus.
// UNWIND traite chaque thème de C001. Le score compte les thèmes distincts partagés.
MATCH (c:Chercheur {id: 'C001'})-[:A_ECRIT]->(:Publication)-[:TRAITE_DE]->(t:Thematique)
WITH c, collect(DISTINCT t) AS themes
UNWIND themes AS theme
MATCH (theme)<-[:TRAITE_DE]-(:Publication)<-[:A_ECRIT]-(autre:Chercheur)
WITH DISTINCT c, autre, theme
WHERE autre <> c AND NOT EXISTS {
    MATCH (c)-[:A_ECRIT]->(:Publication)<-[:A_ECRIT]-(autre)
}
WITH autre, theme ORDER BY theme.nom
RETURN autre.id AS id, autre.nom AS chercheur,
       collect(theme.nom) AS themesCommuns, count(theme) AS score
ORDER BY score DESC, id
LIMIT 10;
