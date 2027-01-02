# Installation

## What you need

- **Python 3.14**
- **PostgreSQL 16**: the application uses features specific to it (full-text search)
- **MailHog**: a fake mail server that catches the emails sent while developing
- **Git**

PostgreSQL and MailHog are expected to run as containers of a Docker network named `dev`, on ports
5432 and 1025. Any PostgreSQL and SMTP server work if you adjust `.env`.

## Step by step

**1. Get the code.**

```bash
git clone https://github.com/EdgarEldy/django_tutorial.git
cd django_tutorial
```

**2. Create a virtual environment**, so that the libraries of this project do not mix with others.

```bash
python -m venv venv
venv\Scripts\activate            # source venv/bin/activate on Linux and macOS
```

**3. Install the dependencies.** `local.txt` includes `base.txt` and adds development tools.

```bash
pip install -r requirements/local.txt
```

**4. Configure.** Copy the example file and set `DB_PASSWORD`. `.env` holds secrets and is never
committed.

```bash
cp .env.example .env
```

**5. Create the database**, then its tables. `migrate` also creates the built-in roles and the first
help page.

```bash
docker exec postgres psql -U postgres -c "CREATE DATABASE django_tutorial"
python manage.py migrate
```

**6. Create an administrator** from `ADMIN_EMAIL` and `ADMIN_PASSWORD`. The command refuses to run
when `DEBUG` is off.

```bash
python manage.py create_dev_admin
```

**7. Add sample data**, then start the server.

```bash
python manage.py loaddata categories products customers
python manage.py runserver
```

| URL | Content |
|---|---|
| http://localhost:8000/ | The application |
| http://localhost:8000/health/ | Answers `ok` when the database responds |
| http://localhost:8000/admin/ | Django admin |
| http://localhost:8025/ | MailHog: read the emails here |

## Environment variables

They are read from `.env` by a small function of the project, without any extra library:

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

`setdefault` means a variable already set in the environment wins over the file.

| Variable | Role | Default in development |
|---|---|---|
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Database | `django_tutorial`, `postgres`, none, `localhost`, `5432` |
| `MAIL_HOST`, `MAIL_PORT`, `MAIL_FROM` | Email | `localhost`, `1025`, `noreply@django-tutorial.local` |
| `ADMINS` | Addresses receiving errors and account locks | empty |
| `SITE_DOMAIN` | Domain written into emailed links, set by the first migration | `localhost:8000` |
| `LOG_LEVEL` | Log verbosity | `INFO` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Development administrator | see `.env.example` |

## More sample data and other commands

| Command | Role |
|---|---|
| `python manage.py seed --count 10 --products 3` | Numbered categories and products; running it again adds nothing |
| `python manage.py import_customers file.csv` | Import customers, a whole file or nothing |
| `python manage.py customer_report example.com` | Customers of an email domain |
| `python manage.py clearsessions` | Remove expired sessions |

## When something goes wrong

| Symptom | Likely cause |
|---|---|
| `connection refused` on 5432 | PostgreSQL is not running, or `DB_HOST` / `DB_PORT` are wrong |
| `password authentication failed` | `DB_PASSWORD` is missing or wrong in `.env` |
| `database "django_tutorial" does not exist` | Step 5 was skipped |
| No activation email | MailHog is not running; look at http://localhost:8025/ |
| Sign-in refused after several tries | The attempt limit: wait or restart the server. A locked account is unlocked by an administrator, or with `create_dev_admin` for the development one |

## Running an older branch

Each branch has its own migrations. Give it its own database, so that the schema of a later branch
does not get in the way:

```bash
git switch feature/categories
docker exec postgres psql -U postgres -c "CREATE DATABASE tutorial_categories"
DB_NAME=tutorial_categories python manage.py migrate    # PowerShell: $env:DB_NAME="tutorial_categories"
```
