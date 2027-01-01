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
