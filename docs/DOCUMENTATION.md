# Documentation technique

## Architecture
| Élément | Rôle | Exposition |
|---|---|---|
| `gitlab` | Dépôts, droits, pipelines | `127.0.0.1:8929` seulement |
| `runner` | Lance un conteneur par job | Réseau `devsecops-lab`, socket Docker de l'hôte |
| `catalogue-initial` | Projet volontairement faible | Interne au labo |
| `catalogue-durci` | Projet corrigé, contrôles bloquants | Privé |

**Ne jamais exposer ce laboratoire sur un réseau** : l'état initial est vulnérable par conception.

## Fichiers
| Chemin | Contenu |
|---|---|
| `lab/docker-compose.yml` | GitLab et runner |
| `depot-initial/`, `depot-durci/` | Application, image et pipeline des deux états |
| `scripts/demarrer.sh` | Reproduction complète |
| `scripts/provisionner.py` | Projets, compte, droits et runners |
| `scripts/audit.sh` | Gitleaks, Semgrep, Trivy |
| `scripts/audit_acces.py` | 9 contrôles d'autorisation, en lecture seule |
| `scripts/pipelines.py` | 4 demandes de fusion : 3 fautives, 1 conforme |
| `scripts/synthese.py` | Tableau avant/après depuis les rapports bruts |

## Preuves
| Affirmation | Fichier |
|---|---|
| Secrets trouvés | `preuves/*/gitleaks.json` (valeurs masquées) |
| Défauts de code | `preuves/*/semgrep.json` |
| Vulnérabilités | `preuves/*/trivy-deps.json`, `trivy-image.json` |
| Défauts du Dockerfile | `preuves/*/trivy-config.json` |
| Autorisations | `preuves/acces.json` |
| Scénarios | `preuves/pipelines.json`, journaux dans `preuves/pipelines/` |
| Interface GitLab | `preuves/captures/` |

Les nombres de vulnérabilités évoluent avec la base Trivy : une nouvelle exécution peut donner d'autres totaux.

## Dépannage
| Symptôme | Solution |
|---|---|
| GitLab reste en `starting` | Attendre jusqu'à 6 minutes ; prévoir 8 Go de RAM |
| Erreur TLS de `pip` derrière un proxy | `CA=/chemin/ca.crt scripts/demarrer.sh` |
| `dependances` échoue sans défaut ajouté | Nouvelle vulnérabilité publiée : mettre à jour `requirements.txt` |
| Jeton expiré (1 jour) | `cd lab && docker compose down -v && rm .jeton`, puis relancer |
