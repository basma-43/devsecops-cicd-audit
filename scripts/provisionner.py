#!/usr/bin/env python3
"""Provisionne le GitLab du labo : 2 projets (initial/durci), comptes, runners, code.
Le jeton d'administration est ephemere (1 jour) et garde dans lab/.jeton (ignore par git)."""
import json
import os
import pathlib
import secrets
import subprocess
import time
import urllib.error
import urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
API = "http://127.0.0.1:8929/api/v4"
GL, RU = "devsecops-lab-gitlab-1", "devsecops-lab-runner-1"


def sh(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout.strip()


def jeton():
    f = R / "lab/.jeton"
    if not f.exists():
        t = "glpat-" + secrets.token_hex(10)
        code = ("u=User.find_by_username('root');t=u.personal_access_tokens.build(name:'labo',scopes:['api'],"
                f"expires_at:1.day.from_now);t.set_token('{t}');t.save!")
        sh("docker", "exec", GL, "gitlab-rails", "runner", code)
        f.touch(mode=0o600)
        f.write_text(t)
    return f.read_text()


def api(m, p, d=None):
    q = urllib.request.Request(API + p, method=m, data=json.dumps(d).encode() if d is not None else None,
                               headers={"PRIVATE-TOKEN": jeton(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as r:
            b = r.read()
            return json.loads(b) if b else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{m} {p}: {e.code} {e.read().decode()[:300]}")


def pousser(v, pid):
    """Un commit initial par projet, via l'API (aucun jeton dans une URL git)."""
    base = R / f"depot-{v}"
    actions = [{"action": "create", "file_path": str(f.relative_to(base)), "content": f.read_text()}
               for f in sorted(base.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]
    api("POST", f"/projects/{pid}/repository/commits",
        {"branch": "main", "commit_message": f"Version {v}", "actions": actions})


def runner(v, pid):
    faible = v == "initial"
    r = api("POST", "/user/runners", {"runner_type": "project_type", "project_id": pid, "description": f"runner-{v}",
                                      "run_untagged": True, "access_level": "not_protected"})
    sh("docker", "exec", RU, "gitlab-runner", "register", "--non-interactive", "--url", "http://gitlab.lab.local",
       "--token", r["token"], "--name", f"runner-{v}", "--executor", "docker", "--docker-image", "python:3.12-alpine",
       "--docker-helper-image", "gitlab/gitlab-runner-helper:x86_64-v17.11.4", "--docker-network-mode", "devsecops-lab", "--docker-pull-policy", "if-not-present",
       f"--docker-privileged={'true' if faible else 'false'}",
       *([] if faible else ["--docker-security-opt", "no-new-privileges", "--docker-volumes", "trivy-cache:/trivy-cache"]))


def main():
    api("PUT", "/application/settings", {"signup_enabled": False, "auto_devops_enabled": False})
    dev = api("POST", "/users", {"username": "dev1", "name": "Developpeur Un", "email": "dev1@example.com",
                                 "password": secrets.token_urlsafe(18), "skip_confirmation": True})
    for v in ("initial", "durci"):
        faible = v == "initial"
        p = api("POST", "/projects", {"name": f"catalogue-{v}", "visibility": "internal" if faible else "private",
                                      "only_allow_merge_if_pipeline_succeeds": not faible,
                                      "only_allow_merge_if_all_discussions_are_resolved": not faible,
                                      "ci_forward_deployment_enabled": True})["id"]
        runner(v, p)
        pousser(v, p)
        time.sleep(3)
        api("POST", f"/projects/{p}/members", {"user_id": dev["id"], "access_level": 40 if faible else 30})
        api("POST", f"/projects/{p}/variables", {"key": "DEPLOY_TOKEN", "value": "FICTIF" + secrets.token_hex(12),
                                                "protected": not faible, "masked": not faible})
        api("DELETE", f"/projects/{p}/protected_branches/main")
        if not faible:
            api("POST", f"/projects/{p}/protected_branches",
                {"name": "main", "push_access_level": 0, "merge_access_level": 40, "allow_force_push": False})
        api("PATCH", f"/projects/{p}/job_token_scope", {"enabled": not faible})
        print("projet", v, p)


if __name__ == "__main__":
    main()
