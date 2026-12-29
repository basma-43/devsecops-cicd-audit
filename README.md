![EMSI](ressources/logo-emsi.png)

# Sujet 9 — DevSecOps Penetration Testing

Réalisé par **Basma ZOUINE** et **Hassan DAHMAN LAGHRARI**, encadrés par **M. BOUKHRI** — EMSI, 5CIR.

Audit et durcissement d'une infrastructure GitLab CI/CD dans un laboratoire Docker local.

| Livrable | Fichier |
|---|---|
| Rapport LaTeX | `rapport/rapport.pdf` (source `rapport.tex`) |
| Documentation technique | `docs/DOCUMENTATION.md` et `preuves/` |
| Code et configurations | `lab/`, `depot-initial/`, `depot-durci/`, `scripts/` |
| Présentation | `presentation/presentation.pptx` et `.pdf` |
| Script oral et questions du jury | `docs/script-presentation.pdf` |
| Explication simple | `docs/explication-projet.pdf` |
| Démonstration vidéo | `demo/demonstration.mp4` |

## Lancer
Prérequis : Docker avec Compose, Python 3.9+, 8 Go de RAM libres (Linux, macOS ou WSL2).

```bash
scripts/demarrer.sh
```

GitLab : <http://127.0.0.1:8929>, compte `root`, mot de passe dans `lab/.env`.

Tous les secrets du dépôt sont fictifs. Usage pédagogique local uniquement.
