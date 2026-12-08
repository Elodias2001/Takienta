# Contribuer

Une contribution qui viole l'un des cinq invariants du produit est refusée, quel que soit son intérêt.

## Les invariants

1. **Zéro dépendance d'exécution**, sur npm comme sur PyPI.
2. **Zéro appel réseau**, à l'exécution comme à la construction.
3. **Aucune donnée sans source** : un enregistrement dont la source n'est pas dans le registre ne passe pas les tests.
4. **Les identifiants sont stables à vie**, jamais réattribués.
5. **Une seule source de vérité** : les données vivent dans `data/`, et les deux paquets en sont générés. Aucune donnée n'est saisie deux fois.

## Corriger ou compléter une donnée

Une correction doit s'appuyer sur un texte : une loi, un décret, une publication officielle. Un article de presse dit où chercher, jamais quoi écrire. Ajoutez le document dans `data/sources/` avec son empreinte, déclarez-le dans `data/sources.json`, puis reconstruisez.

Ne complétez jamais un trou au jugé, et n'ajustez jamais une valeur attendue pour qu'un test passe : si un compte ne tombe pas juste, on cherche pourquoi.

## Préparer l'environnement

Les outils de développement Python (pytest, mypy, jsonschema, build, twine) s'installent dans un environnement local, `.venv/`, ignoré par Git :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
pnpm install
```

## Reconstruire et tester

Depuis l'environnement activé :

```bash
python scripts/construire-donnees.py
node scripts/build-data.mjs
pnpm --filter benin-geo test
python -m pytest packages/python
python -m pytest tests
```

`pnpm --filter benin-geo test` reconstruit le paquet JavaScript avant de le tester. Les tests de `tests/` lisent ce paquet construit, notamment le test de parité entre JavaScript et Python : lancez-les après lui.

Le pipeline se rejoue entièrement hors ligne depuis `data/sources/`.

## Publier une nouvelle version

Cette étape revient à la mainteneuse du projet. Les deux paquets sortent toujours ensemble et avec le même numéro. npm et PyPI refusent de republier un numéro déjà en ligne : une erreur se corrige par une nouvelle version.

**1. Changer le numéro aux trois endroits.** `packages/js/package.json` (`version`), `packages/python/pyproject.toml` (`version`) et `packages/python/src/benin_geo/__init__.py` (`__version__`). Le test `test_versions_identiques` échoue si l'un des trois diffère.

**2. Tout reconstruire et tester**, avec les commandes de la section précédente, plus `pnpm test:site`. Puis commiter le changement de version.

**3. Publier sur npm**, depuis `packages/js` :

```bash
pnpm build
npm publish --dry-run
npm login
npm publish
```

`pnpm build` régénère les données avant de construire : le paquet publie le dossier `dist` tel qu'il est, sans le reconstruire. `--dry-run` affiche le nom, le numéro et la liste des fichiers sans rien envoyer : vérifiez-les avant de publier. `npm login` se fait avec le compte propriétaire du paquet. npm demande un code à usage unique si la double authentification est activée sur ce compte.

**4. Publier sur PyPI**, depuis `packages/python`, dans l'environnement activé :

```bash
rm -rf dist
python -m build
python -m twine check dist/*
python -m twine upload dist/*
```

Vider `dist` d'abord : sinon `twine upload` enverrait aussi les archives de la version précédente. Le paquet embarque `src/benin_geo/_generated.py`, produit par `node scripts/build-data.mjs` (l'étape 3 le régénère ; lancez-le si vous publiez sur PyPI seulement). `twine upload` demande un jeton d'API PyPI : utilisez un jeton limité au projet `benin-geo`, collé à l'invite, jamais écrit dans un fichier du dépôt.

**5. Vérifier depuis les registres**, dans un dossier et un environnement neufs :

```bash
npm view benin-geo version
python3 -m venv /tmp/verif-benin-geo
/tmp/verif-benin-geo/bin/python -m pip install --no-cache-dir benin-geo
/tmp/verif-benin-geo/bin/python -c "import benin_geo; print(benin_geo.__version__)"
```

Les deux numéros affichés doivent être celui de l'étape 1. Pousser ensuite le commit de version.

## Ce qui est refusé

- Une recherche floue ou phonétique : elle rendrait des résultats plausibles mais faux.
- La géométrie dans le paquet principal, pour des raisons de licence.
- Les villages et quartiers de ville dans la première version.
- Une base de données, un backend, un compte, de la télémétrie.

Les commits suivent la convention `feat(data):`, `fix(core):`, `docs:`, `chore:`, en français.
