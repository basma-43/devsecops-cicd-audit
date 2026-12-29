#!/usr/bin/env bash
# Reproduit tout le laboratoire. Prerequis : Docker + Compose, Python 3.9+, 8 Go de RAM libres.
# Derriere un proxy TLS d'entreprise : CA=/chemin/ca.crt scripts/demarrer.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f lab/.env ] || (umask 077; echo "GITLAB_ROOT_PASSWORD=$(python3 -c 'import secrets;print(secrets.token_hex(16))')" > lab/.env)
echo "[1/6] Images"
for i in zricethezav/gitleaks:v8.24.3 semgrep/semgrep:1.120.0 aquasec/trivy:0.63.0 gitlab/gitlab-runner-helper:x86_64-v17.11.4; do
  docker image inspect "$i" >/dev/null 2>&1 || docker pull -q "$i"; done
echo "[2/6] Applications"
for v in initial durci; do docker build -q --network host ${CA:+--secret id=ca,src=$CA} -t labo/app:$v depot-$v; done
docker tag labo/app:durci labo/app:tests
echo "[3/6] Base de vulnerabilites Trivy"
docker run --rm --network host ${HTTPS_PROXY:+-e HTTPS_PROXY} ${CA:+-e SSL_CERT_FILE=/ca.crt -v $CA:/ca.crt:ro} \
  -v trivy-cache:/root/.cache aquasec/trivy:0.63.0 image --download-db-only -q
echo "[4/6] GitLab (3 a 6 minutes)"
(cd lab && docker compose up -d --quiet-pull)
until [ "$(docker inspect -f '{{.State.Health.Status}}' devsecops-lab-gitlab-1)" = healthy ]; do sleep 5; done
[ -f lab/.jeton ] || python3 scripts/provisionner.py
echo "[5/6] Audits"
scripts/audit.sh initial; scripts/audit.sh durci
python3 scripts/synthese.py >/dev/null; python3 scripts/audit_acces.py
echo "[6/6] Validation des controles bloquants"
python3 scripts/pipelines.py
echo "GitLab : http://127.0.0.1:8929 (compte root, mot de passe dans lab/.env)"
echo "Arret et suppression : cd lab && docker compose down -v && rm -f .jeton"
