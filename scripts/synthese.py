#!/usr/bin/env python3
"""Synthese avant/apres a partir des rapports JSON bruts de preuves/."""
import collections
import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "preuves"


def lire(v, f):
    return json.loads((P / v / f).read_text())


def vulns(d):
    # une vulnerabilite = un couple (identifiant, paquet)
    return {(x["VulnerabilityID"], x["PkgName"]): x["Severity"]
            for r in d.get("Results") or [] for x in r.get("Vulnerabilities") or []}


res = {}
for v in ("initial", "durci"):
    r = {"secrets": len(lire(v, "gitleaks.json")), "sast": len(lire(v, "semgrep.json")["results"])}
    for cle, f in (("dependances", "trivy-deps.json"), ("image", "trivy-image.json")):
        r[cle] = dict(collections.Counter(vulns(lire(v, f)).values()))
        r[cle]["TOTAL"] = sum(r[cle].values())
    r["dockerfile"] = sorted({m["ID"] + " " + m["Severity"] + " " + m["Title"] for x in lire(v, "trivy-config.json").get("Results") or []
                              for m in x.get("Misconfigurations") or []})
    res[v] = r
(P / "synthese.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
print(json.dumps(res, indent=2, ensure_ascii=False))
