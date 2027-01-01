"""Name the site and create the first help page and its redirect."""
from django.db import migrations

from config.env import env

PAGE = "/help/getting-started/"
CONTENT = """<h2>Catalogue</h2>
<p>Browse categories and products without an account.</p>
<h2>Your account</h2>
<p>Register, open the link received by email, then sign in. Your profile and
password are in the menu under your name.</p>"""


def create(apps, schema_editor):
    """Idempotent: existing rows are kept."""
    Site = apps.get_model("sites", "Site")
    FlatPage = apps.get_model("flatpages", "FlatPage")
    Redirect = apps.get_model("redirects", "Redirect")
    values = {"domain": env("SITE_DOMAIN", "localhost:8000"), "name": "ShopAdmin"}
    # No explicit id: PostgreSQL must advance its sequence.
    site = Site.objects.order_by("pk").first()
    if site is None:
        site = Site.objects.create(**values)
    else:
        Site.objects.filter(pk=site.pk).update(**values)
    page, _ = FlatPage.objects.get_or_create(url=PAGE, defaults={"title": "Getting started", "content": CONTENT})
    page.sites.add(site.pk)
    Redirect.objects.get_or_create(site_id=site.pk, old_path="/help/", defaults={"new_path": PAGE})


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
        ("sites", "0002_alter_domain_unique"),
        ("flatpages", "0001_initial"),
        ("redirects", "0002_alter_redirect_new_path_help_text"),
    ]

    operations = [migrations.RunPython(create, migrations.RunPython.noop)]
