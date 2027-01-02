# Déploiement

## De la machine de développement à la production

`runserver` est fait pour développer : il n'est ni sûr ni performant. En production :

| Besoin | Réponse du projet |
|---|---|
| Servir l'application | gunicorn (WSGI) |
| Servir les fichiers statiques | WhiteNoise |
| Secrets | Variables d'environnement |
| Sécurité HTTP | `config.settings.production` |

## Ce que changent les réglages de production

`config/settings/production.py`

```python
DEBUG = False
# No default on purpose: the application must not start without them.
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
DATABASES["default"]["PASSWORD"] = os.environ["DB_PASSWORD"]  # noqa: F405

EMAIL_HOST = env("MAIL_HOST")
EMAIL_PORT = int(env("MAIL_PORT", "587"))
EMAIL_HOST_USER = env("MAIL_USERNAME")
EMAIL_HOST_PASSWORD = env("MAIL_PASSWORD")
EMAIL_USE_TLS = env("MAIL_USE_TLS", "true").lower() == "true"

SECURE_SSL_REDIRECT = env("SECURE_SSL_REDIRECT", "true").lower() == "true"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600

LOGGING["handlers"]["console"]["formatter"] = "json"  # noqa: F405

# With DEBUG off, Django serves no static file: WhiteNoise does it from STATIC_ROOT.
# It has to come right after SecurityMiddleware.
MIDDLEWARE.insert(  # noqa: F405
    MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1,  # noqa: F405
    "whitenoise.middleware.WhiteNoiseMiddleware",
)
```

- `DEBUG = False` : les erreurs ne montrent plus le code à l'utilisateur.
- `ALLOWED_HOSTS` : Django refuse les noms d'hôte inconnus.
- Les cookies ne circulent qu'en HTTPS ; HSTS demande au navigateur de ne plus utiliser HTTP.
- WhiteNoise sert les fichiers rassemblés par `collectstatic`.

## L'image Docker

`docker/Dockerfile`

```dockerfile
FROM python:3.14-slim AS build
WORKDIR /app
COPY requirements/ requirements/
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements/production.txt

FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY . .
# collectstatic only needs the settings to load: these values are not kept.
RUN SECRET_KEY=build-only DB_PASSWORD=build-only python manage.py collectstatic --noinput --settings=config.settings.production
RUN useradd --create-home app && mkdir media && chown app media
USER app
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

La construction se fait en deux étapes : la première prépare les paquets, la seconde ne garde que ce
qu'il faut à l'exécution. L'application tourne avec un utilisateur sans privilèges.

## Avec Docker Compose

1. PostgreSQL et MailHog doivent tourner sur le réseau `dev`, et la base doit exister.
2. Renseignez `SECRET_KEY` et `DB_PASSWORD` dans `.env`. Pour générer une clé :

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

3. Démarrez :

```bash
docker compose up --build
```

`docker-compose.yml`

```yaml
services:
  app: &app
    build:
      context: .
      dockerfile: docker/Dockerfile
    env_file: .env
    environment:
      DJANGO_SETTINGS_MODULE: config.settings.production
      DB_HOST: ${DOCKER_DB_HOST:-postgres}
      MAIL_HOST: ${DOCKER_MAIL_HOST:-mailhog}
      MAIL_USE_TLS: "false"
      SECURE_SSL_REDIRECT: "false"
      SECRET_KEY: ${SECRET_KEY:?set SECRET_KEY in .env}
      ALLOWED_HOSTS: ${ALLOWED_HOSTS:-localhost,127.0.0.1}
    command: sh -c "python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:8000"
    volumes:
      - media:/app/media
    ports:
      - "127.0.0.1:${APP_PORT:-8000}:8000"
    networks:
      - dev

  # Removes expired sessions once a day.
  scheduler:
    <<: *app
    command: sh -c "while true; do python manage.py clearsessions; sleep 86400; done"
    volumes: []
    ports: []

volumes:
  media:

networks:
  dev:
    name: ${DOCKER_NETWORK:-dev_default}
    external: true
```

Le service `app` applique les migrations puis lance gunicorn. Le service `scheduler` supprime chaque
jour les sessions expirées. Le port n'est publié que sur `127.0.0.1` : pour exposer l'application,
placez un proxy inverse devant.

4. Créez un premier administrateur (`create_dev_admin` est refusée en production) :

```bash
docker compose exec app python manage.py createsuperuser
```

## Variables de production

| Variable | Rôle | Valeur par défaut |
|---|---|---|
| `SECRET_KEY` | Signature des sessions et des jetons | obligatoire |
| `DB_PASSWORD` | Base de données | obligatoire |
| `ALLOWED_HOSTS` | Noms d'hôte acceptés | vide (`localhost,127.0.0.1` avec compose) |
| `MAIL_HOST`, `MAIL_PORT` | Serveur SMTP | vide, `587` |
| `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_USE_TLS` | Compte SMTP | vide, vide, `true` |
| `SECURE_SSL_REDIRECT` | Redirection de HTTP vers HTTPS | `true` (`false` avec compose) |
| `TRUSTED_PROXY_COUNT` | Proxys inverses dont `X-Forwarded-For` donne l'adresse du client | `0` |
| `SITE_DOMAIN` | Domaine des liens envoyés, lu à la première migration | `localhost:8000` |
| `ADMINS` | Destinataires des erreurs | vide |
| `DOCKER_NETWORK`, `APP_PORT` | Réseau et port de compose | `dev_default`, `8000` |
| `DOCKER_DB_HOST`, `DOCKER_MAIL_HOST` | Services joints depuis le conteneur | `postgres`, `mailhog` |

## Sans Docker

```bash
pip install -r requirements/production.txt
python manage.py check --deploy --settings=config.settings.production
python manage.py migrate --settings=config.settings.production
python manage.py collectstatic --noinput --settings=config.settings.production
gunicorn config.wsgi:application
```

gunicorn ne fonctionne pas sous Windows. `config.asgi:application` peut être servie par un serveur
ASGI, à installer séparément.

## Liste de contrôle

- `check --deploy` relu. Il signale deux avertissements HSTS (sous-domaines et préchargement) : ne
  les activer que si tous les sous-domaines sont en HTTPS.
- Un cache partagé configuré (`CACHES`) avant de lancer plusieurs processus : sans lui, chaque
  processus compte les tentatives de connexion de son côté.
- `media/` et la base sur un stockage persistant et sauvegardé.
- `/health/` surveillé.

## En cas de problème

| Symptôme | Cause probable |
|---|---|
| L'application s'arrête au démarrage avec `KeyError` | `SECRET_KEY` ou `DB_PASSWORD` absent |
| `400 Bad Request` sur toutes les pages | Nom d'hôte absent de `ALLOWED_HOSTS` |
| Pages sans style | `collectstatic` non exécuté |
| Redirections sans fin | Proxy sans `X-Forwarded-Proto` |

## Intégration continue

GitHub Actions s'exécute quand une pull request de `develop` vers `master` est ouverte ou mise à
jour. Elle démarre un PostgreSQL, puis vérifie les migrations manquantes, les contrôles système et
les tests.
