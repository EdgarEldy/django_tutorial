"""`create_dev_admin`: the administrator of a development database.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from apps.accounts import roles
from config.env import env


class Command(BaseCommand):
    """Create or reset the administrator described by ADMIN_EMAIL and ADMIN_PASSWORD.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    help = "Create or reset the development administrator from ADMIN_EMAIL and ADMIN_PASSWORD."

    def handle(self, *args, **options):
        """Refuse outside development, then save the account."""
        if not settings.DEBUG:
            raise CommandError("This command only runs with DEBUG on.")
        email, password = env("ADMIN_EMAIL").lower(), env("ADMIN_PASSWORD")
        if not email or not password:
            raise CommandError("Set ADMIN_EMAIL and ADMIN_PASSWORD in .env.")
        users = get_user_model()._default_manager
        user = users.filter(email__iexact=email).first()
        if user is None:
            user = get_user_model()(username=email.split("@")[0], email=email)
        user.is_staff = user.is_superuser = user.is_active = True
        user.account_locked = False
        try:
            validate_password(password, user)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error
        user.set_password(password)
        user.save()
        user.groups.add(Group.objects.get_or_create(name=roles.ADMIN)[0])
        self.stdout.write(self.style.SUCCESS(f"Administrator {user.get_username()} is ready."))
