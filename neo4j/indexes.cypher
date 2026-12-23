// Les contraintes d'unicité couvrent déjà les identifiants.
CREATE RANGE INDEX publication_annee IF NOT EXISTS FOR (p:Publication) ON (p.annee);
CREATE RANGE INDEX publication_titre IF NOT EXISTS FOR (p:Publication) ON (p.titre);
CREATE RANGE INDEX chercheur_nom IF NOT EXISTS FOR (c:Chercheur) ON (c.nom);
CREATE RANGE INDEX institution_pays IF NOT EXISTS FOR (i:Institution) ON (i.pays);
CREATE RANGE INDEX thematique_nom IF NOT EXISTS FOR (t:Thematique) ON (t.nom);

// Attendre la fin de la construction avant de mesurer les accès.
CALL db.awaitIndexes(120);
SHOW INDEXES YIELD name, state, labelsOrTypes, properties
RETURN name, state, labelsOrTypes, properties ORDER BY name;
