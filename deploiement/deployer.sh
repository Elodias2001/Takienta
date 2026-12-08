#!/bin/sh
# Seule commande que la clé `takienta-ci-deploy` peut lancer sur le VPS.
#
# Installé dans /opt/takienta/deployer.sh par deploiement/installer-cle.sh, et forcé dans
# /root/.ssh/authorized_keys (`restrict,command="/opt/takienta/deployer.sh"`). Quoi que demande le
# client SSH, c'est ce script qui tourne : la commande demandée n'arrive que dans
# SSH_ORIGINAL_COMMAND, et seules les formes ci-dessous sont acceptées. Une clé volée ne donne
# donc ni shell, ni accès aux autres projets du serveur : elle sait seulement redéployer Takienta.
#
#   verifier               état du conteneur, rien ne change
#   deployer [étiquette]   tire l'image et redémarre le site (étiquette : main ou main-<sha court>)
set -eu
set -f # pas d'expansion de motifs dans la commande reçue

cd /opt/takienta
compose() { docker compose -f docker-compose.yml -f docker-compose.prod.yml "$@"; }

# shellcheck disable=SC2086 # découpage voulu en mots, expansion de motifs coupée par set -f
set -- ${SSH_ORIGINAL_COMMAND:-}

case "${1:-}" in
  verifier)
    [ $# -eq 1 ] || { echo "verifier ne prend pas d'argument" >&2; exit 2; }
    compose ps takienta-site
    ;;
  deployer)
    [ $# -le 2 ] || { echo "deployer prend au plus une étiquette" >&2; exit 2; }
    etiquette="${2:-main}"
    case "$etiquette" in
      main | main-[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]) ;;
      *) echo "étiquette refusée : $etiquette" >&2; exit 2 ;;
    esac
    # Prime sur IMAGE_TAG du .env : le déploiement vise exactement l'image construite.
    export IMAGE_TAG="$etiquette"
    # Si le téléchargement échoue, set -e arrête tout : le site en place continue de tourner.
    compose pull takienta-site
    compose up -d takienta-site
    compose ps takienta-site
    ;;
  *)
    echo "commande refusée (permises : verifier, deployer [main|main-<sha>])" >&2
    exit 2
    ;;
esac
