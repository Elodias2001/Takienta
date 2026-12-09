/**
 * Les chiffres et les faits publiés sur le site viennent d'ici, lus dans data/
 * au moment de la construction. Aucun nombre n'est écrit à la main dans une
 * page : un compte qui change dans les données change partout, ou un test échoue.
 */
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const racine = join(dirname(fileURLToPath(import.meta.url)), "..");
const lire = (...c) => JSON.parse(readFileSync(join(racine, ...c), "utf8"));

const departements = lire("data", "departements.json");
const communes = lire("data", "communes.json");
const arrondissements = lire("data", "arrondissements.json");
const calque = lire("data", "poles.json");
const registre = lire("data", "sources.json").sources;
const carte = lire("assets", "carte", "source.json");
const annexe2015 = lire("data", "sources", "loi-2015-01-arrondissements.json");
const figes = new Map(lire("data", "identifiants.snapshot.json").identifiants.map((i) => [i.id, i.nom]));

const distinct = (liste, champ) => [...new Set(liste.map((e) => e[champ]))].sort();
const nombre = (n) => n.toLocaleString("fr-FR").replace(/ | /g, " ");

export const donnees = {
  departements,
  communes,
  arrondissements,
  poles: calque.poles,
  calquePoles: { effectifAu: calque.effectifAu, provisoire: calque.provisoire },
  sources: registre,
  carte,
  compte: {
    departements: departements.length,
    communes: communes.length,
    arrondissements: arrondissements.length,
    poles: calque.poles.length,
    sources: Object.keys(registre).length,
    // Villages et quartiers de ville de l'annexe de la loi n°2015-01 (somme des en-têtes d'arrondissement).
    villages2015: annexe2015.arrondissements.reduce((s, a) => s + a.villagesAnnonces, 0),
    // Noms d'arrondissement dont les accents ne sont pas vérifiables.
    graphiesDeduites: arrondissements.filter((a) => a.graphie === "deduite-du-libelle").length,
  },
  confiance: {
    departements: distinct(departements, "confiance"),
    communes: distinct(communes, "confiance"),
    arrondissements: distinct(arrondissements, "confiance"),
    poles: distinct(calque.poles, "confiance"),
  },
  arrondissementsProvisoires: arrondissements.every((a) => a.provisoire === true),
  // Chefs-lieux de département : nom de la commune, pour l'affichage (décret n°2016-397).
  chefsLieux: departements.map((d) => ({ departement: d.nom, commune: communes.find((c) => c.id === d.chefLieu).nom, source: d.chefLieuSource })),
  aucunChefLieuDePole: calque.poles.every((p) => p.chefLieu === null),
  // Communes dont la loi n°2021-14 écrit le nom autrement qu'à la création des identifiants : l'ancien nom reste un alias.
  renommees: communes.filter((c) => c.nom !== figes.get(c.id)).map((c) => ({ id: c.id, nom: c.nom, ancien: figes.get(c.id) })),
  // Arrondissements dont l'annexe de la loi n°2015-01 change le libellé : même identifiant, l'ancien nom reste un alias.
  arrondissementsRenommes: arrondissements.filter((a) => a.alias).map((a) => ({ id: a.id, nom: a.nom, ancien: a.alias[0] })),
  exemple: arrondissements.find((a) => a.id === "BJ-AL-KAN-04"),
  nombre,
};
