# Deployment

## From development to production

`runserver` is made for developing: it is neither safe nor fast. In production:

| Need | Answer of the project |
|---|---|
| Serve the application | gunicorn (WSGI) |
| Serve static files | WhiteNoise |
| Secrets | Environment variables |
| HTTP security | `config.settings.production` |

## What the production settings change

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

- `DEBUG = False`: errors no longer show code to the user.
- `ALLOWED_HOSTS`: Django refuses unknown host names.
- Cookies travel over HTTPS only; HSTS tells the browser to stop using HTTP.
- WhiteNoise serves the files gathered by `collectstatic`.

## The Docker image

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

The build has two stages: the first prepares the packages, the second keeps only what running needs.
The application runs as an unprivileged user.

## With Docker Compose

1. PostgreSQL and MailHog must run on the `dev` network, and the database must exist.
2. Set `SECRET_KEY` and `DB_PASSWORD` in `.env`. To generate a key:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

3. Start:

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

The `app` service applies the migrations then runs gunicorn. The `scheduler` service removes expired
sessions every day. The port is published on `127.0.0.1` only: to expose the application, put a
reverse proxy in front.

4. Create a first administrator (`create_dev_admin` is refused in production):

```bash
docker compose exec app python manage.py createsuperuser
```

## Production variables

| Variable | Role | Default |
|---|---|---|
| `SECRET_KEY` | Signs sessions and tokens | required |
| `DB_PASSWORD` | Database | required |
| `ALLOWED_HOSTS` | Accepted host names | empty (`localhost,127.0.0.1` with compose) |
| `MAIL_HOST`, `MAIL_PORT` | SMTP server | empty, `587` |
| `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_USE_TLS` | SMTP account | empty, empty, `true` |
| `SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS | `true` (`false` with compose) |
| `TRUSTED_PROXY_COUNT` | Reverse proxies whose `X-Forwarded-For` gives the client address | `0` |
| `SITE_DOMAIN` | Domain of emailed links, read by the first migration | `localhost:8000` |
| `ADMINS` | Recipients of errors | empty |
| `DOCKER_NETWORK`, `APP_PORT` | Network and port of compose | `dev_default`, `8000` |
| `DOCKER_DB_HOST`, `DOCKER_MAIL_HOST` | Services reached from the container | `postgres`, `mailhog` |

## Without Docker

```bash
pip install -r requirements/production.txt
python manage.py check --deploy --settings=config.settings.production
python manage.py migrate --settings=config.settings.production
python manage.py collectstatic --noinput --settings=config.settings.production
gunicorn config.wsgi:application
```

gunicorn does not run on Windows. `config.asgi:application` can be served by an ASGI server, to be
installed separately.

## Checklist

- Read `check --deploy`. It reports two HSTS warnings (subdomains and preload): enable them only when
  every subdomain is served over HTTPS.
- Configure a shared cache (`CACHES`) before running several processes: without it, each process
  counts sign-in attempts on its own.
- Keep `media/` and the database on persistent, backed up storage.
- Monitor `/health/`.

## When something goes wrong

| Symptom | Likely cause |
|---|---|
| The application stops at start with `KeyError` | `SECRET_KEY` or `DB_PASSWORD` missing |
| `400 Bad Request` on every page | Host name missing from `ALLOWED_HOSTS` |
| Pages without style | `collectstatic` not run |
| Endless redirects | Proxy without `X-Forwarded-Proto` |

## Continuous integration

GitHub Actions runs when a pull request from `develop` into `master` is opened or updated. It starts
a PostgreSQL, then checks missing migrations, system checks and tests.
