"""Create the `ADMIN` and `USER` roles and give one to every existing account."""
from django.apps import apps as global_apps
from django.contrib.auth.management import create_permissions
from django.db import migrations

APPS = ["auth", "accounts", "catalog", "customers", "orders"]
MANAGED = [
    ("catalog", "category"),
    ("catalog", "product"),
    ("customers", "customer"),
    ("orders", "order"),
    ("auth", "group"),
    ("accounts", "user"),
]
USER_CODENAMES = ["view_category", "view_product"]


def create_roles(apps, schema_editor):
    """Permissions are normally created after `migrate`: create them first."""
    database = schema_editor.connection.alias
    for label in APPS:
        config = global_apps.get_app_config(label)
        create_permissions(config, apps=apps, using=database, verbosity=0)

    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    User = apps.get_model("accounts", "User")
    admin, _ = Group.objects.using(database).get_or_create(name="ADMIN")
    user, _ = Group.objects.using(database).get_or_create(name="USER")
    for app_label, model in MANAGED:
        admin.permissions.add(
            *Permission.objects.using(database).filter(
                content_type__app_label=app_label, content_type__model=model
            )
        )
    user.permissions.add(
        *Permission.objects.using(database).filter(
            content_type__app_label="catalog", codename__in=USER_CODENAMES
        )
    )
    # Staff accounts managed the store before roles existed: they keep doing so.
    for account in User.objects.using(database).all():
        account.groups.add(admin if account.is_staff else user)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_user_case_insensitive_constraints"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("catalog", "0004_custom_permissions"),
        ("customers", "0001_initial"),
        ("orders", "0002_custom_permissions"),
    ]

    operations = [migrations.RunPython(create_roles, migrations.RunPython.noop)]
