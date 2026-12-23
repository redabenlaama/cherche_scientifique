const database = db.getSiblingDB("research_db");

database.runCommand({
    collMod: "institutions",

    validator: {
        $jsonSchema: {
            bsonType: "object",

            required: ["id", "nom", "ville", "pays"],

            properties: {
                id: {
                    bsonType: "string",
                    pattern: "^I[0-9]{3}$"
                },

                nom: {
                    bsonType: "string",
                    minLength: 2
                },

                ville: {
                    bsonType: "string",
                    minLength: 2
                },

                pays: {
                    bsonType: "string",
                    minLength: 2
                }
            }
        }
    },

    validationLevel: "strict",
    validationAction: "error"
});

const nom = { bsonType: "string", minLength: 2 };
const idThematique = { bsonType: "string", pattern: "^T[0-9]{3}$" };
const idRevue = { bsonType: "string", pattern: "^R[0-9]{3}$" };
const idChercheur = { bsonType: "string", pattern: "^C[0-9]{3}$" };
const idPublication = { bsonType: "string", pattern: "^P[0-9]{4}$" };

// Chaque champ décrit dans ces collections est obligatoire.
function appliquerSchema(collection, champs) {
    return database.runCommand({
        collMod: collection,
        validator: {
            $jsonSchema: {
                bsonType: "object",
                required: Object.keys(champs),
                properties: champs
            }
        },
        validationLevel: "strict",
        validationAction: "error"
    });
}

appliquerSchema("thematiques", {
    id: idThematique,
    nom: nom
});

appliquerSchema("revues", {
    id: idRevue,
    nom: nom,
    thematique_id: idThematique
});

appliquerSchema("chercheurs", {
    id: idChercheur,
    nom: nom,
    email: { bsonType: "string", pattern: "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$" },
    institution_id: { bsonType: "string", pattern: "^I[0-9]{3}$" },
    thematique_id: idThematique
});

appliquerSchema("publications", {
    id: idPublication,
    titre: { bsonType: "string", minLength: 2 },
    annee: { bsonType: "int" },
    resume: { bsonType: "string", minLength: 1 },
    auteurs: {
        bsonType: "array",
        minItems: 1,
        items: {
            bsonType: "object",
            required: ["id", "nom"],
            properties: { id: idChercheur, nom: nom }
        }
    },
    mots_cles: {
        bsonType: "array",
        items: { bsonType: "string", minLength: 1 }
    },
    thematique_id: idThematique,
    revue_id: idRevue,
    // Une publication peut ne citer aucun autre article du jeu de données.
    references: {
        bsonType: "array",
        uniqueItems: true,
        items: idPublication
    }
});
