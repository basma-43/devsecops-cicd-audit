#!/usr/bin/env python3
"""Valide les controles bloquants du projet durci par demandes de fusion.
Chaque branche introduit un defaut inoffensif que le pipeline doit refuser ; une branche saine doit passer."""
import json
import re
import time
import urllib.request
from provisionner import API, R, api, jeton

P = "/projects/root%2Fcatalogue-durci"
ini = R / "depot-initial"
CAS = {
    "conforme": ("docs/note.md", "Catalogue de demonstration.\n", "success"),
    "secret-fictif": ("config.txt", (ini / "config.env").read_text(), "failed"),
    "code-faible": ("ancien.py", (ini / "app.py").read_text(), "failed"),
    "dependance-obsolete": ("ancien/requirements.txt", (ini / "requirements.txt").read_text(), "failed"),
}


def journal(j):
    q = urllib.request.Request(f"{API}{P}/jobs/{j['id']}/trace", headers={"PRIVATE-TOKEN": jeton()})
    t = urllib.request.urlopen(q, timeout=30).read().decode()
    return re.sub(r"\x1b\[[0-9;]*[mK]|section_(start|end):\d+:\w+\r?", "", t)


def main():
    for m in api("GET", P + "/merge_requests?state=opened"):
        api("PUT", P + f"/merge_requests/{m['iid']}", {"state_event": "close"})
    ci = (R / "depot-durci/.gitlab-ci.yml").read_text()
    sfx = str(int(time.time()))
    suivi = {}
    for nom, (chemin, contenu, attendu) in CAS.items():
        br = f"essai/{nom}-{sfx}"
        api("POST", P + "/repository/commits", {"branch": br, "start_branch": "main", "commit_message": f"Essai : {nom}",
            "actions": [{"action": "create", "file_path": chemin.replace("note", "note-" + sfx), "content": contenu},
                        {"action": "update", "file_path": ".gitlab-ci.yml", "content": ci + f"# essai {sfx}\n"}]})
        mr = api("POST", P + "/merge_requests", {"source_branch": br, "target_branch": "main", "title": f"Essai : {nom}"})
        suivi[nom] = (br, mr["iid"], attendu)
    res, fin = {}, time.time() + 200
    while len(res) < len(suivi) and time.time() < fin:
        time.sleep(5)
        for nom, (br, iid, attendu) in suivi.items():
            pl = api("GET", P + f"/pipelines?ref={br.replace('/', '%2F')}")
            if nom in res or not pl or pl[0]["status"] not in ("success", "failed"):
                continue
            jobs = api("GET", P + f"/pipelines/{pl[0]['id']}/jobs")
            mr = api("GET", P + f"/merge_requests/{iid}")
            d = R / "preuves/pipelines"
            d.mkdir(exist_ok=True)
            for j in jobs:
                if j["status"] in ("success", "failed"):
                    (d / f"{nom}-{j['name']}.log").write_text(journal(j))
            res[nom] = {"pipeline": pl[0]["id"], "statut": pl[0]["status"], "attendu": attendu,
                        "jobs": {j["name"]: j["status"] for j in jobs}, "duree_s": sum(j["duration"] or 0 for j in jobs),
                        "fusion": mr["detailed_merge_status"], "mr": iid}
    if res.get("conforme", {}).get("statut") == "success":
        for _ in range(10):
            m = api("GET", P + f"/merge_requests/{res['conforme']['mr']}")
            if m["detailed_merge_status"] == "mergeable":
                api("PUT", P + f"/merge_requests/{m['iid']}/merge", {})
                res["conforme"]["fusion"] = "merged"
                break
            time.sleep(2)
    (R / "preuves/pipelines.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))
    print("CONFORME" if len(res) == len(CAS) and all(r["statut"] == r["attendu"] for r in res.values()) else "ECART")


if __name__ == "__main__":
    main()
