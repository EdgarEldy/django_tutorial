# Installation

## Ce qu'il faut

- **Python 3.14**
- **PostgreSQL 16** : l'application utilise des fonctions qui lui sont propres (recherche en texte
  intégral)
- **MailHog** : un faux serveur de messagerie qui capture les e-mails envoyés en développement
- **Git**

PostgreSQL et MailHog sont censés tourner comme conteneurs d'un réseau Docker nommé `dev`, sur les
ports 5432 et 1025. Tout serveur PostgreSQL et SMTP convient si vous adaptez `.env`.

## Pas à pas

**1. Récupérer le code.**

```bash
git clone https://github.com/EdgarEldy/django_tutorial.git
cd django_tutorial
```

**2. Créer un environnement virtuel**, pour que les bibliothèques du projet ne se mêlent pas aux
autres.

```bash
python -m venv venv
venv\Scripts\activate            # source venv/bin/activate sous Linux et macOS
```

**3. Installer les dépendances.** `local.txt` inclut `base.txt` et ajoute les outils de
développement.

```bash
pip install -r requirements/local.txt
```

**4. Configurer.** Copiez le fichier d'exemple et renseignez `DB_PASSWORD`. `.env` contient des
secrets et n'est jamais commité.

```bash
cp .env.example .env
```

**5. Créer la base**, puis ses tables. `migrate` crée aussi les rôles prédéfinis et la première page
d'aide.

```bash
docker exec postgres psql -U postgres -c "CREATE DATABASE django_tutorial"
python manage.py migrate
```

**6. Créer un administrateur** à partir de `ADMIN_EMAIL` et `ADMIN_PASSWORD`. La commande refuse de
s'exécuter quand `DEBUG` est désactivé.

```bash
python manage.py create_dev_admin
```

**7. Ajouter des données d'exemple**, puis démarrer le serveur.

```bash
python manage.py loaddata categories products customers
python manage.py runserver
```

| URL | Contenu |
|---|---|
| http://localhost:8000/ | L'application |
| http://localhost:8000/health/ | Répond `ok` quand la base répond |
| http://localhost:8000/admin/ | Administration Django |
| http://localhost:8025/ | MailHog : les e-mails se lisent ici |

## Variables d'environnement

Elles sont lues dans `.env` par une petite fonction du projet, sans bibliothèque supplémentaire :

`config/env.py`

```python
def load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines from a .env file without overriding real variables."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
```

Avec `setdefault`, une variable déjà définie dans l'environnement l'emporte sur le fichier.

| Variable | Rôle | Valeur par défaut en développement |
|---|---|---|
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Base de données | `django_tutorial`, `postgres`, aucune, `localhost`, `5432` |
| `MAIL_HOST`, `MAIL_PORT`, `MAIL_FROM` | E-mail | `localhost`, `1025`, `noreply@django-tutorial.local` |
| `ADMINS` | Adresses recevant les erreurs et les verrouillages de compte | vide |
| `SITE_DOMAIN` | Domaine inscrit dans les liens envoyés, fixé par la première migration | `localhost:8000` |
| `LOG_LEVEL` | Niveau de journalisation | `INFO` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Administrateur de développement | voir `.env.example` |

## Autres données et commandes

| Commande | Rôle |
|---|---|
| `python manage.py seed --count 10 --products 3` | Catégories et produits numérotés ; la relancer n'ajoute rien |
| `python manage.py import_customers fichier.csv` | Importe des clients, le fichier entier ou rien |
| `python manage.py customer_report example.com` | Clients d'un domaine de messagerie |
| `python manage.py clearsessions` | Supprime les sessions expirées |

## En cas de problème

| Symptôme | Cause probable |
|---|---|
| `connection refused` sur 5432 | PostgreSQL est arrêté, ou `DB_HOST` / `DB_PORT` sont faux |
| `password authentication failed` | `DB_PASSWORD` absent ou faux dans `.env` |
| `database "django_tutorial" does not exist` | L'étape 5 a été sautée |
| Pas d'e-mail d'activation | MailHog est arrêté ; voir http://localhost:8025/ |
| Connexion refusée après plusieurs essais | La limite de tentatives : patientez ou redémarrez le serveur. Un compte verrouillé se déverrouille par un administrateur, ou avec `create_dev_admin` pour le sien |

## Lancer une branche plus ancienne

Chaque branche a ses propres migrations. Donnez-lui sa base, pour que le schéma d'une branche plus
tardive ne gêne pas :

```bash
git switch feature/categories
docker exec postgres psql -U postgres -c "CREATE DATABASE tutorial_categories"
DB_NAME=tutorial_categories python manage.py migrate    # PowerShell : $env:DB_NAME="tutorial_categories"
```
