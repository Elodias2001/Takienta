#!/usr/bin/env bash
# Installe la clé de déploiement de Takienta : une clé qui ne sait faire qu'une chose.
#
# À lancer depuis le Mac, à la racine du dépôt :
#   VPS_HOST=<adresse du VPS> ./deploiement/installer-cle.sh
#
# Ce que fait le script (on peut le relancer : il remplace la clé au lieu d'en ajouter une) :
#   1. crée la paire local-secrets/takienta-ci-deploy_ed25519 si elle n'existe pas (jamais commitée) ;
#   2. copie deploiement/deployer.sh dans /opt/takienta/deployer.sh sur le VPS ;
#   3. ajoute la clé publique à /root/.ssh/authorized_keys, restreinte à ce seul script
#      (`restrict,command=...`), après une copie de sauvegarde datée du fichier ;
#   4. vérifie que la clé lance `verifier` et qu'elle est refusée pour toute autre commande ;
#   5. range la clé privée et l'adresse dans l'environnement GitHub `prod` du dépôt, pour deploy.yml.
#
# Variables :
#   VPS_HOST   obligatoire, adresse du VPS (jamais écrite dans le dépôt)
#   ADMIN_KEY  clé d'administration pour l'installation, par défaut ~/.ssh/gcw_deploy
#   SANS_GITHUB=1  saute l'étape 5
set -euo pipefail

cd "$(dirname "$0")/.."

VPS_HOST="${VPS_HOST:?VPS_HOST requis : VPS_HOST=<adresse> ./deploiement/installer-cle.sh}"
ADMIN_KEY="${ADMIN_KEY:-$HOME/.ssh/gcw_deploy}"
DEPOT="Elodias2001/Takienta"
SITE_HOST="takienta.sabar.app"
NOM="takienta-ci-deploy"
CLE="local-secrets/${NOM}_ed25519"

etape() { printf '\n== %s\n' "$*"; }
admin() { ssh -i "$ADMIN_KEY" -o IdentitiesOnly=yes -o BatchMode=yes "root@$VPS_HOST" "$@"; }
avec_cle() { ssh -i "$CLE" -o IdentitiesOnly=yes -o BatchMode=yes "root@$VPS_HOST" "$@"; }

[ -f "$ADMIN_KEY" ] || { echo "clé d'administration introuvable : $ADMIN_KEY" >&2; exit 1; }
git check-ignore -q local-secrets || { echo "local-secrets/ n'est pas ignoré par Git : arrêt" >&2; exit 1; }

etape "1. Paire de clés"
mkdir -p local-secrets
if [ -f "$CLE" ]; then
  echo "déjà présente : $CLE (réutilisée)"
else
  ssh-keygen -q -t ed25519 -N "" -C "$NOM" -f "$CLE"
  echo "créée : $CLE"
fi
chmod 600 "$CLE"
PUB_B64="$(base64 < "$CLE.pub" | tr -d '\n')"
ssh-keygen -lf "$CLE.pub"

etape "2. Script forcé sur le VPS"
admin 'cat > /opt/takienta/deployer.sh.nouveau \
  && chown root:root /opt/takienta/deployer.sh.nouveau \
  && chmod 700 /opt/takienta/deployer.sh.nouveau \
  && sh -n /opt/takienta/deployer.sh.nouveau \
  && mv /opt/takienta/deployer.sh.nouveau /opt/takienta/deployer.sh \
  && ls -l /opt/takienta/deployer.sh' < deploiement/deployer.sh

etape "3. Clé restreinte dans authorized_keys"
admin "bash -s -- $PUB_B64" <<'DISTANT'
set -euo pipefail
AK=/root/.ssh/authorized_keys
PUB="$(printf '%s' "$1" | base64 -d)"
case "$PUB" in "ssh-ed25519 "*" takienta-ci-deploy") ;; *) echo "clé publique inattendue" >&2; exit 1 ;; esac
SAUVEGARDE="$AK.avant-takienta-$(date +%Y%m%d-%H%M%S)"
cp -p "$AK" "$SAUVEGARDE"
{ grep -v ' takienta-ci-deploy$' "$AK" || true; printf 'restrict,command="/opt/takienta/deployer.sh" %s\n' "$PUB"; } > "$AK.nouveau"
# Garde-fou : toutes les autres lignes restent identiques, et il y a exactement une ligne Takienta.
cmp -s <(grep -v ' takienta-ci-deploy$' "$AK" || true) <(grep -v ' takienta-ci-deploy$' "$AK.nouveau" || true) \
  || { echo "les autres clés auraient changé : arrêt, rien n'est remplacé" >&2; rm -f "$AK.nouveau"; exit 1; }
[ "$(grep -c ' takienta-ci-deploy$' "$AK.nouveau")" = 1 ] || { echo "ligne Takienta en double : arrêt" >&2; rm -f "$AK.nouveau"; exit 1; }
chown root:root "$AK.nouveau" && chmod 600 "$AK.nouveau" && mv "$AK.nouveau" "$AK"
echo "sauvegarde : $SAUVEGARDE"
grep ' takienta-ci-deploy$' "$AK" | cut -c1-70
DISTANT

etape "4. Essais de la clé"
avec_cle verifier
if avec_cle 'cat /etc/hostname' >/dev/null 2>&1; then
  echo "ERREUR : la clé a pu lancer une autre commande" >&2; exit 1
fi
echo "commande arbitraire refusée : bon"

if [ "${SANS_GITHUB:-}" = 1 ]; then
  etape "5. GitHub sauté (SANS_GITHUB=1)"
else
  etape "5. Environnement GitHub prod"
  GH_TOKEN="$(gh auth token --user Elodias2001)"
  export GH_TOKEN
  gh api -X PUT "repos/$DEPOT/environments/prod" --silent
  gh secret set VPS_SSH_PRIVATE_KEY --env prod --repo "$DEPOT" < "$CLE"
  gh secret set VPS_HOST --env prod --repo "$DEPOT" --body "$VPS_HOST"
  gh secret set VPS_USER --env prod --repo "$DEPOT" --body root
  gh variable set SITE_HOST --env prod --repo "$DEPOT" --body "$SITE_HOST"
  gh secret list --env prod --repo "$DEPOT"
  gh variable list --env prod --repo "$DEPOT"
fi

etape "Terminé"
echo "Déployer : onglet Actions du dépôt, « Deploy (prod) », Run workflow."
