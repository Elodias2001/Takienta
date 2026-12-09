# -*- coding: utf-8 -*-
"""Pipeline hors ligne : sources archivées vers data/departements.json, communes.json, poles.json.

Entrées (toutes dans le dépôt, aucun appel réseau) :
  data/identifiants.snapshot.json    identifiants figés, noms au figeage et parents
  data/sources/loi-2021-14-communes.json   articles 4 et 5 de la loi 2021-14 : noms des départements et des communes
  data/rapprochement-communes.json   les six libellés de la loi 2013-05 qui diffèrent du nom au figeage
  data/sources/cm-2026-10-07-poles.json    composition des pôles (compte rendu du Conseil des ministres)
  data/sources/loi-2013-05-arrondissements.json   annexe de la loi 2013-05 : libellés des communes, clés de l'instantané
  data/sources/loi-2015-01-arrondissements.json   annexe de la loi 2015-01, qui remplace celle de 2013 (arrondissements et villages)
  data/rapprochement-arrondissements.json   libellés d'arrondissement de 2015 qui diffèrent de la clé de 2013
  data/identifiants-arrondissements.snapshot.json identifiants d'arrondissement
  data/sources.json                  registre des sources

Sorties : data/departements.json, communes.json, arrondissements.json, poles.json.

Usage : python3 scripts/construire-donnees.py [--verifier]
--verifier ne réécrit rien et échoue si les fichiers committés diffèrent de la sortie."""
import json, os, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arrondissements_donnees import lister
from libelles_arrondissements import cle

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCE_DEPARTEMENTS = "loi-2021-14"   # article 4 (la loi 97-028 est abrogée par son article 562)
SOURCE_COMMUNES = "loi-2021-14"       # article 5
SOURCE_POLES = "cm-2026-10-07"        # compte rendu du Conseil des ministres, point I-1
SOURCE_CHEFS_LIEUX = "decret-2016-397"  # chefs-lieux des départements (article 1er) ; aucun texte pour les autres niveaux
# Annexe de la loi 2013-05 telle que remplacée par la loi 2015-01 : unités maintenues par l'article 562 de la loi 2021-14.
SOURCE_ARRONDISSEMENTS = "loi-2015-01"
# Décision d'Elodias du 2026-12-08 : officiels, après une recherche d'un texte postérieur à 2015 restée vaine (voir la
# note de la source loi-2015-01 dans data/sources.json).
ARRONDISSEMENTS_PROVISOIRES = False
# Ordre d'affichage des pôles, inchangé depuis le premier calque. Aucun texte ne fixe de chef-lieu de pôle.
ORDRE_POLES = ["Nord-Ouest", "Nord-Est", "Centre", "Sud-Ouest", "Sud-Est", "Grand-Nokoué"]

def lire(*chemin):
    with open(os.path.join(RACINE, *chemin), encoding="utf-8") as f:
        return json.load(f)

def sans_accents(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()

def tri(nom):
    s = sans_accents(nom).lower()
    return s[4:] if s.startswith("les ") else s

def id_pole(nom):
    parties = nom.replace("-", " ").split()
    lettres = "".join(p[0] for p in parties) if len(parties) > 1 else parties[0][:2]
    return "PO-" + sans_accents(lettres).upper()

def construire():
    snap = lire("data", "identifiants.snapshot.json")
    annexe = lire("data", "sources", "loi-2013-05-arrondissements.json")
    rapprochements = lire("data", "rapprochement-communes.json")["communes"]
    loi = lire("data", "sources", "loi-2021-14-communes.json")
    entree_poles = lire("data", "sources", "cm-2026-10-07-poles.json")
    registre = lire("data", "sources.json")["sources"]
    for s in (SOURCE_DEPARTEMENTS, SOURCE_COMMUNES, SOURCE_POLES, SOURCE_CHEFS_LIEUX):
        if s not in registre:
            raise SystemExit("source absente du registre : " + s)

    deps_figes = {i["nom"]: i for i in snap["identifiants"] if i["type"] == "departement"}
    ids_deps = {nom: i["id"] for nom, i in deps_figes.items()}
    ids_par_id = {i["id"]: i for i in snap["identifiants"] if i["type"] == "commune"}
    ids_deps_par_cle = {cle(nom): ident for nom, ident in ids_deps.items()}

    # Libellés de l'annexe de la loi 2013-05 : chaque libellé imprimé est rapproché du nom au figeage (seul, ou par le
    # fichier de rapprochement), avec contrôle du département. Ils servent de forme de contrôle et d'alias.
    par_cle = {cle(i["nom"]): i for i in ids_par_id.values()}
    inverse = {}
    for cid, libelle in rapprochements.items():
        if libelle in inverse:
            raise SystemExit("libellé rapproché deux fois : " + libelle)
        inverse[libelle] = cid
    libelle_2013, rapproches = {}, set()
    for c in annexe["communes"]:
        libelle = c["libelle"]
        cible = ids_par_id[inverse[libelle]] if libelle in inverse else par_cle.get(cle(libelle))
        if cible is None:
            raise SystemExit("libellé de la loi 2013-05 sans commune : " + libelle)
        if ids_deps_par_cle.get(cle(c["departement"])) != cible["parent"]:
            raise SystemExit("département de la loi 2013-05 incohérent pour " + libelle)
        if cible["id"] in libelle_2013:
            raise SystemExit("commune appariée deux fois : " + cible["nom"])
        libelle_2013[cible["id"]] = libelle
        if cle(libelle) != cle(cible["nom"]):
            rapproches.add(cible["id"])
    if rapproches != set(rapprochements):
        raise SystemExit("rapprochement inutile ou manquant : %s" % sorted(rapproches ^ set(rapprochements)))
    manquantes = [i["nom"] for i in ids_par_id.values() if i["id"] not in libelle_2013]
    if manquantes != ["Cotonou"]:
        raise SystemExit("seule Cotonou peut ne pas avoir d'en-tête de commune dans l'annexe : %s" % manquantes)

    # Noms en vigueur : articles 4 et 5 de la loi 2021-14. Chaque nom est contrôlé contre le nom au figeage ou le
    # libellé de 2013, dans le même département. L'identifiant ne change jamais ; l'ancien nom devient un alias.
    if {cle(n) for n in loi["departements"]} != set(ids_deps_par_cle):
        raise SystemExit("départements de la loi 2021-14 différents de l'instantané")
    nom_dep = {ids_deps_par_cle[cle(n)]: n for n in loi["departements"]}
    nom_commune = {}
    for dep, noms in loi["departements"].items():
        dep_id = ids_deps_par_cle[cle(dep)]
        for n in noms:
            candidats = [i["id"] for i in ids_par_id.values() if i["parent"] == dep_id
                         and cle(n) in {cle(i["nom"]), cle(libelle_2013.get(i["id"], ""))}]
            if len(candidats) != 1:
                raise SystemExit("commune de la loi 2021-14 sans correspondance unique : %s (%s)" % (n, dep))
            if candidats[0] in nom_commune:
                raise SystemExit("commune de la loi 2021-14 citée deux fois : " + n)
            nom_commune[candidats[0]] = n
    if set(nom_commune) != set(ids_par_id):
        raise SystemExit("communes absentes de la loi 2021-14 : %s" % sorted(set(ids_par_id) - set(nom_commune)))

    def alias_de(i, nom):
        """Ancien nom (au figeage) s'il diffère, puis libellé de 2013 s'il n'est pas déjà retrouvable sans accents."""
        alias = [i["nom"]] if i["nom"] != nom else []
        lib = libelle_2013.get(i["id"])
        if lib and cle(lib) not in {cle(nom), cle(i["nom"])}:
            alias.append(lib)
        return alias

    def entite(i, nom, source, confiance, releve, alias=None):
        e = {"id": i["id"], "type": i["type"], "nom": nom, "tri": tri(nom),
             "parent": i["parent"], "source": source, "releveLe": releve, "confiance": confiance}
        if alias:
            e["alias"] = alias
        return e

    releve_loi = registre[SOURCE_DEPARTEMENTS]["dateReleve"]
    releve_communes = registre[SOURCE_COMMUNES]["dateReleve"]
    departements = sorted((entite(i, nom_dep[i["id"]], SOURCE_DEPARTEMENTS, registre[SOURCE_DEPARTEMENTS]["confiance"],
                                  releve_loi, alias_de(i, nom_dep[i["id"]]))
                           for i in snap["identifiants"] if i["type"] == "departement"), key=lambda e: e["tri"])
    communes = sorted((entite(i, nom_commune[i["id"]], SOURCE_COMMUNES, registre[SOURCE_COMMUNES]["confiance"],
                              releve_communes, alias_de(i, nom_commune[i["id"]]))
                       for i in snap["identifiants"] if i["type"] == "commune"), key=lambda e: (e["parent"], e["tri"]))

    # Chefs-lieux des départements : la localité désignée par le décret 2016-397, rattachée à la commune du même
    # département qui porte son nom (nom en vigueur, nom au figeage ou alias). Correspondance unique exigée.
    decret = lire("data", "sources", "decret-2016-397-chefs-lieux.json")["chefsLieux"]
    if {cle(d) for d in decret} != set(ids_deps_par_cle):
        raise SystemExit("départements du décret 2016-397 différents de l'instantané")
    for d in departements:
        localite = next(v for k, v in decret.items() if ids_deps_par_cle[cle(k)] == d["id"])
        trouve = [c["id"] for c in communes if c["parent"] == d["id"]
                  and cle(localite) in {cle(f) for f in (c["nom"], ids_par_id[c["id"]]["nom"], *c.get("alias", ()))}]
        if len(trouve) != 1:
            raise SystemExit("chef-lieu du décret 2016-397 sans commune unique : %s (%s)" % (localite, d["nom"]))
        d["chefLieu"] = trouve[0]
        d["chefLieuSource"] = SOURCE_CHEFS_LIEUX

    # Arrondissements : la liste de l'annexe de la loi 2015-01, avec les identifiants de l'instantané. La clé d'un
    # identifiant est le libellé imprimé en 2013 : un libellé de 2015 s'y rattache s'il a la même clé dans la même
    # commune (accents, espaces et ponctuation ignorés), sinon par le fichier de rapprochement, justifié ligne à ligne.
    if SOURCE_ARRONDISSEMENTS not in registre:
        raise SystemExit("source absente du registre : " + SOURCE_ARRONDISSEMENTS)
    annexe_2015 = lire("data", "sources", "loi-2015-01-arrondissements.json")
    figes = {(i["parent"], i["cle"]): i["id"] for i in lire("data", "identifiants-arrondissements.snapshot.json")["identifiants"]}
    par_cle_figee = {}
    for parent, c in figes:
        par_cle_figee.setdefault((parent, cle(c)), []).append(c)
    if any(len(v) > 1 for v in par_cle_figee.values()):
        raise SystemExit("deux clés figées identiques une fois normalisées")
    rapprochement = {(r["commune"], r["libelle2015"]): r["libelle2013"]
                     for r in lire("data", "rapprochement-arrondissements.json")["arrondissements"]}
    anciens = {(x["commune_id"], x["cle"]): x for x in lister(annexe, communes)}
    liste = lister(annexe_2015, communes)
    arrondissements, utilises, rapproches = [], set(), set()
    for x in liste:
        if x["rang"] is not None:
            cle_figee = x["cle"]
        elif (x["commune_id"], x["cle"]) in rapprochement:
            cle_figee = rapprochement[(x["commune_id"], x["cle"])]
            if cle(cle_figee) == cle(x["cle"]):
                raise SystemExit("rapprochement inutile : " + x["cle"])
            rapproches.add((x["commune_id"], x["cle"]))
        else:
            cle_figee = (par_cle_figee.get((x["commune_id"], cle(x["cle"]))) or [None])[0]
        if (x["commune_id"], cle_figee) not in figes:
            raise SystemExit("arrondissement de 2015 sans identifiant figé : %s %s" % (x["commune_id"], x["cle"]))
        if (x["commune_id"], cle_figee) in utilises:
            raise SystemExit("identifiant figé attribué deux fois : %s %s" % (x["commune_id"], cle_figee))
        utilises.add((x["commune_id"], cle_figee))
        ancien = anciens[(x["commune_id"], cle_figee)]
        if x["graphie"] != "attestee" and ancien["graphie"] == "attestee" and cle(ancien["nom"]) == cle(x["nom"]):
            # Aucun village de 2015 n'atteste la graphie, mais un village homonyme du même arrondissement l'attestait
            # dans l'annexe de 2013 (texte officiel lui aussi) : on la garde, plutôt que de perdre un accent attesté.
            x = dict(x, nom=ancien["nom"], tri=ancien["tri"], graphie="attestee")
        e = {"id": figes[(x["commune_id"], cle_figee)], "type": "arrondissement", "nom": x["nom"], "tri": x["tri"],
             "parent": x["commune_id"], "source": SOURCE_ARRONDISSEMENTS,
             "releveLe": registre[SOURCE_ARRONDISSEMENTS]["dateReleve"],
             "confiance": registre[SOURCE_ARRONDISSEMENTS]["confiance"], "provisoire": ARRONDISSEMENTS_PROVISOIRES,
             "graphie": x["graphie"]}
        if cle(ancien["nom"]) != cle(x["nom"]):
            e["alias"] = [ancien["nom"]]  # nom tiré du libellé de 2013 : un arrondissement renommé reste trouvable
        if x["rang"] is None:
            e["libelleLoi"] = x["libelleLoi"]
        arrondissements.append(e)
    if utilises != set(figes):
        raise SystemExit("identifiants figés sans arrondissement en 2015 : %s" % sorted(set(figes) - utilises))
    if rapproches != set(rapprochement):
        raise SystemExit("rapprochement d'arrondissement inutilisé : %s" % sorted(set(rapprochement) - rapproches))
    arrondissements.sort(key=lambda e: e["id"])

    # Pôles : composition du compte rendu du 7 octobre 2026, noms contrôlés contre le nom en vigueur, le nom au
    # figeage ou un alias. Aucun texte ne fixe de chef-lieu : null partout. Communes dans l'ordre du champ tri.
    if sorted(entree_poles["poles"]) != sorted(ORDRE_POLES):
        raise SystemExit("pôles du compte rendu différents de ceux attendus : %s" % sorted(entree_poles["poles"]))
    formes = {}
    for c in communes:
        for f in {c["nom"], ids_par_id[c["id"]]["nom"], *c.get("alias", ())}:
            formes.setdefault(cle(f), set()).add(c["id"])
    poles, vues = [], set()
    for nom in ORDRE_POLES:
        ids = []
        for n in entree_poles["poles"][nom]:
            trouve = formes.get(cle(n), set())
            if len(trouve) != 1:
                raise SystemExit("commune du compte rendu sans correspondance unique : " + n)
            ids.append(next(iter(trouve)))
        if vues & set(ids) or len(set(ids)) != len(ids):
            raise SystemExit("commune rangée dans deux pôles : " + nom)
        vues |= set(ids)
        noms = {c["id"]: c["tri"] for c in communes}
        poles.append({"id": id_pole(nom), "nom": nom, "chefLieu": None,
                      "communes": sorted(ids, key=lambda i: noms[i]),
                      "source": SOURCE_POLES, "confiance": registre[SOURCE_POLES]["confiance"]})
    if vues != set(ids_par_id):
        raise SystemExit("communes sans pôle : %s" % sorted(set(ids_par_id) - vues))
    calque = {"schemaVersion": 1, "calque": "poles", "effectifAu": registre[SOURCE_POLES]["datePublication"],
              "provisoire": registre[SOURCE_POLES]["confiance"] == "provisoire", "poles": poles}
    return {"departements.json": departements, "communes.json": communes, "arrondissements.json": arrondissements, "poles.json": calque}

def serialiser(doc):
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"

if __name__ == "__main__":
    sorties = construire()
    ecart = False
    for nom, doc in sorties.items():
        chemin = os.path.join(RACINE, "data", nom)
        if "--verifier" in sys.argv:
            actuel = open(chemin, encoding="utf-8").read() if os.path.exists(chemin) else None
            if actuel != serialiser(doc):
                print("écart :", nom); ecart = True
        else:
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(serialiser(doc))
            print("écrit :", nom)
    sys.exit(1 if ecart else 0)
