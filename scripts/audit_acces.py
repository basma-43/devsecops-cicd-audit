#!/usr/bin/env python3
"""Audit en lecture seule des autorisations GitLab CI/CD. Ne lit jamais la valeur des variables dans le rapport."""
import json
import re
from provisionner import R, RU, api, sh

toml = sh("docker", "exec", RU, "cat", "/etc/gitlab-runner/config.toml")
res = {}
for v in ("initial", "durci"):
    p = api("GET", f"/projects/root%2Fcatalogue-{v}")
    i = p["id"]
    br = api("GET", f"/projects/{i}/protected_branches")
    var = api("GET", f"/projects/{i}/variables")
    mem = [m for m in api("GET", f"/projects/{i}/members") if m["username"] != "root"]
    bloc = next(b for b in toml.split("[[runners]]") if f'name = "runner-{v}"' in b or f"runner-{v}" in b)
    res[v] = {
        "Projet prive": p["visibility"] == "private",
        "Branche main protegee": any(b["name"] == "main" for b in br),
        "Push direct sur main interdit": any(b["name"] == "main" and all(a["access_level"] == 0 for a in b["push_access_levels"]) for b in br),
        "Fusion conditionnee au pipeline": bool(p["only_allow_merge_if_pipeline_succeeds"]),
        "Variables CI protegees": all(x["protected"] for x in var),
        "Variables CI masquees": all(x["masked"] for x in var),
        "Developpeur au moindre privilege": all(m["access_level"] <= 30 for m in mem),
        "Portee du jeton de job limitee": api("GET", f"/projects/{i}/job_token_scope")["inbound_enabled"],
        "Runner non privilegie": not re.search(r"privileged = true", bloc),
    }
(R / "preuves/acces.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
print(f"{'Controle':38}{'initial':>10}{'durci':>10}")
for k in res["initial"]:
    print(f"{k:38}" + "".join(f"{'OK' if res[v][k] else 'ECHEC':>10}" for v in res))
for v in res:
    print(v, sum(res[v].values()), "/", len(res[v]))
