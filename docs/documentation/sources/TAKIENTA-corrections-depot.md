# Corrections à examiner dans le dépôt Takienta

Fichier interne. Ne pas publier avec la documentation. Base : commit `15748a8`, branche `publication`, relevé du 26/10/2026. Le dépôt est destiné à devenir public : ce fichier se garde hors des PDF et se commite seulement si Elodias le décide.

## Commandes et configuration

| ✔ | # | Fichier | Constat | Correction proposée |
|---|---|---|---|---|
| ☑ | 1 | `docs/05-contribuer.md` (section « Reconstruire et tester ») | cite `python3 -m pytest` ; le `python3` du système n'a pas pytest (relevé le 26/10/2026 : `No module named pytest`) ; la CI lance `python -m pytest tests` et `python -m pytest packages/python` après installation de `requirements-dev.txt` | préciser « depuis l'environnement où `requirements-dev.txt` est installé » et les deux chemins (`tests`, `packages/python`) |
| ☑ | 2 | `docs/01-demarrage.md`, `README.md` | la création de l'environnement Python local (`.venv/`) n'est écrite nulle part | ajouter la commande utilisée par Elodias (à confirmer) |
| ☑ | 3 | `docs/05-contribuer.md` | `pnpm --filter benin-geo test` reconstruit avant de tester (`pnpm build && vitest run`) : la fiche ne le dit pas | une phrase |
| ☑ | 4 | `.dockerignore` | `docs/documentation/` (PDF) entrera dans le contexte de build une fois créé | ajouter `docs/documentation` |

## Documentation périmée

| ✔ | # | Fichier | Constat | Correction proposée |
|---|---|---|---|---|
| ☑ | 5 | `docs/cadrage/MESSAGE-NOUVELLE-CONVERSATION.md` | renvoie à `~/Documents/Projets/Elodias/labo/benin-geo/PROMPT-TAKIENTA.md`, chemin d'avant le déplacement dans le dépôt | remplacer par `docs/cadrage/PROMPT-TAKIENTA.md` |
| ☑ | 6 | `site/config.mjs` (`hebergement.journaux`) | affirme `json-file`, 10 Mo × 3 fichiers ; `docker-compose.yml` ne configure aucune journalisation | confirmer que c'est le réglage du démon Docker de l'hôte, et le dire dans le commentaire |

## Identité et publication

| ✔ | # | Fichier | Constat | Correction proposée |
|---|---|---|---|---|
| ☑ | 7 | `packages/js/package.json` (`author`), `packages/python/pyproject.toml` (`authors`) | l'adresse de l'identité Git (`olouwagnon@gmail.com`) est publiée dans les métadonnées npm et PyPI ; `AGENTS.md` interdit cette adresse dans les pages du site seulement | décider si c'est voulu ; sinon utiliser l'adresse du site à la prochaine version |
| ☑ | 8 | `docs/cadrage/` | les notes de cadrage et le message de reprise sont dans le dépôt, destiné à devenir public | relire avant la mise en public |

## En-têtes HTTP constatés en production (26/10/2026, `curl -sI https://takienta.sabar.app/`)

| ✔ | # | Fichier | Constat | Correction proposée |
|---|---|---|---|---|
| ☑ | 9 | `nginx.conf`, `nginx-securite.conf` | aucun `Strict-Transport-Security` dans la réponse (ni nginx ni Traefik n'en posent, à ce relevé) ; l'en-tête `server: nginx/1.27.5` expose la version (`server_tokens` non désactivé) | décider d'ajouter HSTS (côté Traefik ou nginx) et `server_tokens off` ; non fait ici |

## Outillage de publication

| ✔ | # | Fichier | Constat | Correction proposée |
|---|---|---|---|---|
| ☑ | 10 | `requirements-dev.txt` | `twine`, utilisé pour publier sur PyPI (relevé de la conversation du 09/10/2026), n'y figure pas ; la procédure de publication n'est écrite nulle part | ajouter `twine` ou écrire la procédure dans `docs/05-contribuer.md` |

## Suivi du 08/12/2026

Les dix points sont traités, commités (`bf0dd8c`, `9cc45da`), poussés et déployés le 08/12/2026.

1 à 3. `docs/05-contribuer.md` : nouvelle section « Préparer l'environnement » (`python3 -m venv .venv`, activation, `requirements-dev.txt`, `pnpm install`), commandes lancées depuis l'environnement activé, deux chemins de pytest, et une phrase sur la reconstruction faite par `pnpm --filter benin-geo test`. La fiche de contribution est le bon endroit ; `01-demarrage.md` vise les utilisateurs et n'a pas besoin du `.venv/`.
4. `.dockerignore` : `docs/documentation` ajouté. Le site ne lit que `docs/*.md`.
5. `MESSAGE-NOUVELLE-CONVERSATION.md` : le chemin du cadrage pointe vers `docs/cadrage/PROMPT-TAKIENTA.md`. La section 2 du message (projet « vide », ancien chemin) reste un texte historique.
6. Vérifié sur le VPS en lecture seule : `/etc/docker/daemon.json` règle `json-file`, `10m`, `3`, et le conteneur `takienta-site` les applique. Commentaire de `site/config.mjs` précisé.
7. Décision d'Elodias : l'adresse du site (`nounagnonadimou@gmail.com`) remplace l'identité Git dans `package.json` et `pyproject.toml`. Effet à la prochaine version publiée : la 0.1.0 en ligne garde l'ancienne adresse.
8. Relu : ni secret, ni adresse IP. Restent visibles l'adresse de l'identité Git, l'alias SSH `github-perso`, des chemins locaux, le nom du réseau Traefik `gcw-public` et des renvois à Récade. Le dépôt est déjà public : ces éléments sont en ligne, à retirer de l'historique seulement si Elodias le décide.
9. Décision d'Elodias : `server_tokens off` dans `nginx.conf`, `Strict-Transport-Security: max-age=31536000` (sans `includeSubDomains`) dans `nginx-securite.conf`. Vérifié sur l'image construite en local : `Server: nginx` sans version et HSTS sur chaque route testée. En production depuis le 08/12/2026, vérifié en HTTPS sur pages, vignettes, polices, icônes et 404.
10. `twine>=6` ajouté à `requirements-dev.txt`, et procédure de publication écrite dans `docs/05-contribuer.md` (« Publier une nouvelle version », commandes à blanc testées).
