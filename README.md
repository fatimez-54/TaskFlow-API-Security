# TaskFlow API — API Security Essentials

Projet pédagogique local : API REST multi-utilisateurs avec trois vulnérabilités intentionnelles, puis leurs corrections.

> **Avertissement :** la configuration vulnérable est exclusivement destinée à un laboratoire local. Ne l'exposez jamais sur Internet et n'utilisez aucune donnée réelle.

## Prérequis
- Docker Desktop avec Docker Compose
- Python 3.10+
- (Optionnel) Postman

## 1. Démarrer la version vulnérable

Dans un terminal, à la racine du projet :

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f api
```

API : http://localhost:8000  
Swagger : http://localhost:8000/docs

Le mode par défaut est `vulnerable`. Il présente volontairement :
- BOLA : lecture/modification/suppression d'une tâche par ID sans contrôle du propriétaire.
- Broken Authentication : JWT sans `exp` et secret de laboratoire faible `123456`.
- Security Misconfiguration : Swagger/OpenAPI exposés et stack trace renvoyée par `/debug-error`.

## 2. Tester les fonctionnalités

Ouvrir Swagger et commencer par :
1. `POST /register` — créer un utilisateur.
2. `POST /login` — récupérer `access_token`.
3. Cliquer sur **Authorize** et saisir `Bearer <token>` si demandé.
4. Créer une tâche avec `POST /tasks`.
5. Tester `GET /tasks`, `GET /tasks/{id}`, `PUT` et `DELETE`.
6. Tester `GET /profile`.

## 3. Lancer les scripts d'exploitation

Sur l'ordinateur hôte, installer les dépendances :

```bash
python -m venv .venv
# Windows PowerShell :
.venv\Scripts\Activate.ps1
# macOS/Linux :
source .venv/bin/activate
pip install -r requirements.txt
```

Puis, avec l'API vulnérable démarrée :

```bash
python exploits/exploit_bola.py
python exploits/exploit_auth.py
python exploits/exploit_misconfig.py
```

Conserver les sorties et captures d'écran pour le rapport.

## 4. Passer en version corrigée

Arrêter et supprimer le conteneur API (les données PostgreSQL sont conservées) :

```bash
docker compose down
```

Configurer les variables pour le mode corrigé.

Windows PowerShell :
```powershell
$env:APP_ENV="secure"
$env:JWT_SECRET="REMPLACER_PAR_UN_SECRET_ALEATOIRE_LONG"
docker compose up --build -d
```

macOS/Linux :
```bash
APP_ENV=secure JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')" docker compose up --build -d
```

En mode `secure` :
- chaque opération sur une tâche vérifie `task.user_id == current_user.id`;
- les JWT expirent après 30 minutes;
- la documentation Swagger, ReDoc et OpenAPI est désactivée;
- les erreurs internes ne renvoient pas de stack trace.

Rejouer les trois scripts. Ils doivent maintenant montrer le refus d'accès BOLA, un JWT avec expiration et l'absence de documentation/stack trace publique.

Pour revenir au laboratoire vulnérable :
```bash
docker compose down
# Windows PowerShell :
$env:APP_ENV="vulnerable"; $env:JWT_SECRET="123456"
docker compose up --build -d
```

## 5. Arrêter et réinitialiser

Arrêter les services :
```bash
docker compose down
```

Supprimer aussi les données de la base (ATTENTION : suppression définitive des données du laboratoire) :
```bash
docker compose down -v
```

## Endpoints

| Méthode | Route | Rôle |
|---|---|---|
| POST | `/register` | Inscription |
| POST | `/login` | Connexion |
| GET | `/profile` | Profil courant |
| GET | `/tasks` | Lister ses tâches |
| POST | `/tasks` | Créer une tâche |
| GET | `/tasks/{task_id}` | Lire une tâche |
| PUT | `/tasks/{task_id}` | Modifier une tâche |
| DELETE | `/tasks/{task_id}` | Supprimer une tâche |
| GET | `/debug-error` | Déclencheur d'erreur contrôlé pour le laboratoire |

## Limites pédagogiques à connaître
- Ce dépôt est un point de départ fonctionnel, pas une solution prête pour production.
- Pour une vraie production, ajouter notamment migrations Alembic, limitation de débit, politique CORS stricte, gestion des secrets, logs structurés, tests automatisés et validation stricte des emails.
- Le déclencheur `/debug-error` est uniquement un endpoint de démonstration et doit être supprimé du vrai produit.
- Le secret de mode vulnérable est volontairement faible et ne doit jamais être réutilisé.
