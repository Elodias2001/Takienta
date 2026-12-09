# -*- coding: utf-8 -*-
"""L'extrait de l'annexe de la loi 2015-01 se referme sur ses propres totaux, et chaque libellé changé depuis 2013 se
rattache à son identifiant figé par une ligne justifiée. Les valeurs attendues sont imprimées dans la loi (titre : 5295
villages et quartiers de ville ; en-têtes de département) : on ne les ajuste pas."""
import hashlib, json, os, sys, unittest
from collections import Counter

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
from libelles_arrondissements import cle  # noqa: E402


def lire(*chemin):
    with open(os.path.join(RACINE, *chemin), encoding="utf-8") as f:
        return json.load(f)


E = lire("data", "sources", "loi-2015-01-arrondissements.json")
A, C, D = E["arrondissements"], E["communes"], E["departements"]
E13 = lire("data", "sources", "loi-2013-05-arrondissements.json")
RAPPROCHEMENT = lire("data", "rapprochement-arrondissements.json")["arrondissements"]


class Annexe2015(unittest.TestCase):
    def test_la_loi_archivee_est_celle_qui_est_citee(self):
        chemin = os.path.join(RACINE, E["source"]["loi"]["archive"])
        empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
        self.assertEqual(empreinte, E["source"]["loi"]["sha256"])
        self.assertEqual(empreinte, lire("data", "sources.json")["sources"]["loi-2015-01"]["sha256"])

    def test_546_arrondissements_et_5295_villages(self):
        self.assertEqual(len(A), 546)
        self.assertEqual(sum(a["villagesAnnonces"] for a in A), 5295)

    def test_12_departements_et_77_communes_dont_cotonou(self):
        self.assertEqual(len(D), 12)
        self.assertEqual(len(C), 77)
        self.assertEqual([c["libelle"] for c in C if c["departement"] == "LITTORAL"], ["COTONOU"])

    def test_chaque_liste_compte_le_nombre_annonce(self):
        for a in A:
            self.assertEqual(len(a["villages"]), a["villagesAnnonces"], (a["commune"], a["libelle"], a["rang"]))

    def test_chaque_commune_se_referme(self):
        for c in C:
            somme = sum(a["villagesAnnonces"] for a in A if a["commune"] == c["libelle"] and a["departement"] == c["departement"])
            self.assertEqual(somme, c["villagesAnnonces"], c["libelle"])

    def test_chaque_departement_se_referme(self):
        """En 2015, contrairement à 2013, chaque département imprime un nombre et ce nombre tombe juste."""
        for d in D:
            somme = sum(a["villagesAnnonces"] for a in A if a["departement"] == d["libelle"])
            self.assertEqual(somme, d["villagesAnnonces"], d["libelle"])

    def test_aucun_arrondissement_en_double_ni_lecture_douteuse(self):
        cles = [(a["departement"], a["commune"], a["libelle"], a["rang"]) for a in A]
        self.assertEqual(len(cles), len(set(cles)))
        for a in A:
            for v in a["villages"]:
                self.assertNotIn("[", v)
                self.assertEqual(v, " ".join(v.split()))

    def test_arrondissements_numerotes_des_grandes_villes(self):
        n = Counter(a["commune"] for a in A if a["rang"])
        self.assertEqual(n, Counter({"COTONOU": 13, "PORTO-NOVO": 5, "PARAKOU": 3}))
        self.assertTrue(all(a["libelle"] is None for a in A if a["rang"]))

    def test_kandi_garde_ses_trois_arrondissements_numerotes(self):
        kandi = {a["libelle"] for a in A if a["commune"] == "KANDI"}
        self.assertTrue({"KANDI 1", "KANDI 2", "KANDI 3"} <= kandi)


class DepuisLAnnexe2013(unittest.TestCase):
    """Comparaison arrondissement par arrondissement : aucun créé, aucun supprimé, les seuls libellés changés sont
    ceux du fichier de rapprochement."""

    def test_memes_arrondissements_qu_en_2013_au_rapprochement_pres(self):
        renommes = {(r["commune"], cle(r["libelle2015"])): cle(r["libelle2013"]) for r in RAPPROCHEMENT}
        communes13 = {(cle(c["departement"]), cle(c["libelle"])) for c in E13["communes"]}
        self.assertEqual(len(communes13), 76)  # 2013 : pas d'en-tête pour Cotonou
        par_commune_13 = Counter(cle(a["commune"] or "COTONOU") for a in E13["arrondissements"])
        par_commune_15 = Counter(cle(a["commune"]) for a in A)
        # Boukoumbé (2013) s'imprime Boukombé en 2015 : c'est le nom de la commune dans la loi 2021-14.
        par_commune_13["BOUKOMBE"] = par_commune_13.pop("BOUKOUMBE")
        self.assertEqual(par_commune_13, par_commune_15)
        self.assertEqual(len(renommes), 16)

    def test_chaque_rapprochement_est_justifie_par_les_villages(self):
        """Même commune, libellé différent une fois accents et ponctuation retirés, même nombre de villages à un près,
        et au moins le tiers des villages de 2013 retrouvés sous le même nom."""
        for r in RAPPROCHEMENT:
            self.assertNotEqual(cle(r["libelle2015"]), cle(r["libelle2013"]), r)
            self.assertTrue(r["justification"].strip(), r)
            a15 = [a for a in A if a["libelle"] == r["libelle2015"]]
            a13 = [a for a in E13["arrondissements"] if a["libelle"] == r["libelle2013"]]
            self.assertEqual((len(a15), len(a13)), (1, 1), r)
            v15, v13 = {cle(v) for v in a15[0]["villages"]}, {cle(v) for v in a13[0]["villages"]}
            self.assertLessEqual(abs(len(v15) - len(v13)), 1, r)
            self.assertGreaterEqual(3 * len(v15 & v13), len(v13), r)


if __name__ == "__main__":
    unittest.main()
