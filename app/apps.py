from django.apps import AppConfig

class AppConfig(AppConfig):
    name = 'app'
    # The legacy migrations were generated with 32-bit keys.
    default_auto_field = 'django.db.models.AutoField'
