#!/usr/bin/env bash
# Audit Gitleaks + Semgrep + Trivy. Usage : scripts/audit.sh initial|durci
set -uo pipefail
cd "$(dirname "$0")/.."
v=${1:?initial ou durci}; src=$PWD/depot-$v; out=$PWD/preuves/$v; mkdir -p "$out"
T="docker run --rm -v trivy-cache:/root/.cache -v $src:/src:ro -v $out:/out -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:0.63.0"
docker run --rm -v "$src":/src:ro -v "$out":/out zricethezav/gitleaks:v8.24.3 dir /src --redact --no-banner --exit-code 0 -f json -r /out/gitleaks.json 2> "$out/gitleaks.log" &
docker run --rm -v "$src":/src:ro -v "$PWD/depot-durci/security":/r:ro -v "$out":/out -w /src semgrep/semgrep:1.120.0 \
  semgrep scan --config /r/semgrep.yml --metrics=off --disable-version-check --no-git-ignore --json -o /out/semgrep.json . > "$out/semgrep.log" 2>&1 &
wait
# Trivy verrouille son cache : executions successives
$T fs --skip-db-update --scanners vuln -q -f json -o /out/trivy-deps.json /src
$T image --skip-db-update --scanners vuln -q -f json -o /out/trivy-image.json labo/app:$v
$T config -q --skip-check-update -f json -o /out/trivy-config.json /src
