# Modèle de données

Ce que porte un enregistrement, et comment lire les niveaux de confiance. La règle de fond : aucune donnée sans source, et la source est dans la donnée elle-même.

## Un enregistrement

```json
{
  "id": "BJ-AL-KAN-04",
  "type": "arrondissement",
  "nom": "Kandi 1",
  "tri": "kandi 1",
  "parent": "BJ-AL-KAN",
  "source": "loi-2015-01",
  "releveLe": "2026-12-08",
  "confiance": "officielle",
  "provisoire": false,
  "graphie": "deduite-du-libelle",
  "libelleLoi": "KANDI 1"
}
```

| Champ | Sens |
|---|---|
| `id` | Identifiant stable à vie, voir les [identifiants](04-identifiants.html) |
| `type` | `departement`, `commune` ou `arrondissement` |
| `nom` | Nom affiché |
| `tri` | Clé de tri : sans accents, en minuscules, sans l'article « Les », tirets conservés |
| `parent` | Identifiant du niveau supérieur, absent pour un département |
| `alias` | Variantes d'orthographe relevées dans les sources, telles quelles |
| `source` | Identifiant d'une entrée du registre `sources` |
| `releveLe` | Date du relevé, au format AAAA-MM-JJ |
| `confiance` | `officielle`, `derivee` ou `provisoire` |

## Les trois niveaux de confiance

- **`officielle`** : la source est un texte de loi, un décret ou une décision publiée par le Secrétariat général du Gouvernement, archivé dans le dépôt avec son empreinte SHA-256.
- **`derivee`** : la source est un document institutionnel ou un ouvrage qui n'est pas un texte légal. La donnée est recoupée mais pas établie par la loi.
- **`provisoire`** : la source est un communiqué de presse, ou un état que rien ne confirme encore.

Un article de presse n'est jamais une source : il dit où chercher, pas quoi écrire.

## Les chefs-lieux

Chaque département porte un champ `chefLieu` : l'identifiant de la commune où se trouve la localité chef-lieu désignée par le décret n°2016-397 du 7 juillet 2016 (elle porte le nom de la commune). Le champ `chefLieuSource` cite ce décret, car le département lui-même vient de la loi n°2021-14. Les communes et les arrondissements n'ont pas de chef-lieu dans les données : la loi n°2021-14 (article 25) prévoit un décret qui n'a pas été trouvé. Les pôles non plus : aucun texte n'en fixe.

## Les noms des communes

Le nom affiché est celui de l'article 5 de la loi n°2021-14 portant code de l'administration territoriale, le texte le plus récent. Quelques communes y sont écrites autrement qu'à la création des identifiants (par exemple Ouassa-Péhunco, autrefois Péhunco, ou Sèmè-Podji, autrefois Sèmè-Kpodji). Leur identifiant ne change jamais : l'ancien nom passe dans `alias`, et `chercher` trouve la commune par l'un ou l'autre. La page de provenance du site en donne la liste complète.

## Les arrondissements

Leur liste vient de l'annexe de la loi n°2015-01 du 6 mars 2015, qui remplace celle de la loi n°2013-05 et que la loi n°2021-14 (article 562) maintient. Elle a été relevée à l'image dans la copie publiée par l'Assemblée nationale, archivée dans le dépôt. Aucun arrondissement n'a été créé ni supprimé depuis 2013. Ceux dont le libellé a changé (Djidja devenu Djidja Centre, par exemple) gardent leur identifiant : le nom de 2013 passe dans `alias`, et `chercher` les trouve par l'un ou l'autre. Le 8 décembre 2026, aucun texte postérieur modifiant cette liste n'a été trouvé (hors loi n°2021-14) : le niveau n'est plus marqué provisoire.

La loi imprime les noms d'arrondissement en majuscules, presque toujours sans accents. Le champ `graphie` dit ce que vaut l'orthographe affichée :

- `attestee` : la loi l'écrit ainsi (arrondissements numérotés), ou un village du même arrondissement, de même nom, l'atteste (dans l'annexe de 2015, ou à défaut dans celle de 2013 quand le libellé n'a pas changé).
- `deduite-du-libelle` : le libellé de la loi a seulement été remis en casse de titre. Les accents ne sont pas vérifiables, aucun n'a été ajouté de mémoire.

Le champ `libelleLoi` garde le libellé tel qu'imprimé.

## Les pôles

Les six pôles de développement ont été créés par le Conseil des ministres du 7 octobre 2026. Son compte rendu, publié par le Secrétariat général du Gouvernement et archivé dans le dépôt, donne leur composition commune par commune : le calque est `officielle`, daté du 7 octobre 2026 et versionné à part des autres niveaux. Ce n'est pas un décret, et aucun décret n'a été retrouvé. Chaque pôle réunit des départements entiers, sauf le Grand-Nokoué, formé de cinq communes : Cotonou (le Littoral entier), Abomey-Calavi et Ouidah (Atlantique), Porto-Novo et Sèmè-Podji (Ouémé). L'Atlantique et l'Ouémé sont donc répartis entre deux pôles chacun. Le compte rendu ne fixe aucun chef-lieu : `chefLieu` vaut `null` pour les six pôles, plutôt qu'une valeur devinée.

Un pôle n'apparaît jamais dans l'identifiant d'une commune.

## Le registre des sources

Chaque entrée de `sources` décrit un document : intitulé, éditeur, nature, date de publication, adresse, date du relevé, empreinte SHA-256, chemin de l'archive et niveau de confiance. Les portails officiels étant parfois indisponibles, les documents qui fondent des données sont archivés dans le dépôt, et le build ne rappelle jamais le réseau.

## Ce que le modèle ne contient pas

Pas de géométrie, pas de codes postaux ni téléphoniques, pas de villages ni de quartiers de ville. Un trou documenté vaut mieux qu'une valeur inventée.
