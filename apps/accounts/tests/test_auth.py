"""Tests of registration, sign-in, lock and access rules.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from apps.accounts import services
from apps.accounts.models import User

PASSWORD = "Str0ng-pass-word!"


class AuthTestCase(TestCase):
    """An account and empty attempt counters.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create alice and forget earlier attempts."""
        cache.clear()
        self.user = User.objects.create_user("alice", "alice@example.com", PASSWORD)

    def sign_in(self, identifier="alice", password=PASSWORD, **data):
        """Post the sign-in form."""
        return self.client.post(
            reverse("login"), {"username": identifier, "password": password, **data}
        )

    def is_signed_in(self):
        """Tell whether the client holds a session."""
        return "_auth_user_id" in self.client.session


class RegistrationTests(AuthTestCase):
    """Sign-up.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def register(self, **changes):
        """Post the registration form with one account."""
        data = {"username": "bob", "email": "Bob@Example.com", "password1": PASSWORD, "password2": PASSWORD}
        return self.client.post(reverse("register"), {**data, **changes})

    def test_01_should_create_and_sign_in_when_data_is_valid(self):
        """The account exists, in lower case, and is signed in."""
        self.assertRedirects(self.register(), reverse("home"))

        self.assertEqual(User.objects.get(username="bob").email, "bob@example.com")
        self.assertTrue(self.is_signed_in())

    def test_02_should_refuse_when_password_is_too_simple(self):
        """The validators run on sign-up."""
        response = self.register(password1="onlyletterspassword", password2="onlyletterspassword")

        self.assertContains(response, "one digit and one symbol")
        self.assertFalse(User.objects.filter(username="bob").exists())

    def test_03_should_refuse_when_email_exists_in_another_case(self):
        """Emails are unique whatever their case."""
        self.assertContains(self.register(email="ALICE@example.com"), "already exists")

    def test_04_should_refuse_when_username_holds_an_at_sign(self):
        """A username cannot impersonate an email."""
        self.assertContains(self.register(username="alice@example.com"), "cannot contain")


class LoginTests(AuthTestCase):
    """Sign-in and sign-out.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_sign_in_when_username_is_used(self):
        """The usual identifier."""
        self.assertRedirects(self.sign_in(), reverse("home"))

    def test_02_should_sign_in_when_email_is_used(self):
        """The email works, whatever its case."""
        self.assertRedirects(self.sign_in("ALICE@example.com"), reverse("home"))

    def test_03_should_refuse_when_password_is_wrong(self):
        """The page is shown again."""
        self.assertContains(self.sign_in(password="wrong"), "inline-error")
        self.assertFalse(self.is_signed_in())

    def test_04_should_refuse_when_account_is_locked(self):
        """A locked account cannot sign in."""
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        self.sign_in()

        self.assertFalse(self.is_signed_in())

    def test_05_should_refuse_when_account_is_inactive(self):
        """Nor can a disabled one."""
        User.objects.filter(pk=self.user.pk).update(is_active=False)

        self.sign_in()

        self.assertFalse(self.is_signed_in())

    def test_06_should_end_open_session_when_account_gets_locked(self):
        """The lock applies to the next request."""
        self.sign_in()
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        response = self.client.get(reverse("home"))

        self.assertRedirects(response, reverse("login") + "?next=/", fetch_redirect_response=False)

    def test_07_should_end_with_browser_when_remember_me_is_off(self):
        """The session cookie has no lifetime."""
        self.sign_in()

        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_08_should_keep_session_when_remember_me_is_on(self):
        """The session outlives the browser."""
        self.sign_in(remember_me="on")

        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_09_should_ignore_next_when_it_points_elsewhere(self):
        """No open redirect."""
        response = self.client.post(
            reverse("login") + "?next=https://evil.example.org/",
            {"username": "alice", "password": PASSWORD},
        )

        self.assertRedirects(response, reverse("home"))

    def test_10_should_sign_out_when_logout_is_posted(self):
        """Sign-out is a POST."""
        self.sign_in()

        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertFalse(self.is_signed_in())

    def test_11_should_refuse_when_logout_is_a_get(self):
        """A link cannot sign the user out."""
        self.sign_in()

        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)


class AttemptLimitTests(AuthTestCase):
    """Repeated failures.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_block_source_when_attempts_are_exhausted(self):
        """Even the right password is refused for a while."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.sign_in(password="wrong")

        self.assertContains(self.sign_in(), "Too many attempts")
        self.assertFalse(self.is_signed_in())

    def test_02_should_lock_account_when_failures_pile_up(self):
        """Failures from several sources lock the account."""
        for attempt in range(services.FAILURES_BEFORE_LOCK):
            self.client.defaults["REMOTE_ADDR"] = f"10.0.0.{attempt % 3}"
            self.sign_in(password="wrong")

        self.user.refresh_from_db()
        self.assertTrue(self.user.account_locked)

    def test_03_should_reset_counters_when_sign_in_succeeds(self):
        """Old mistakes are forgotten."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE - 1):
            self.sign_in(password="wrong")
        self.sign_in()
        self.client.post(reverse("logout"))
        self.sign_in(password="wrong")

        self.sign_in()

        self.assertTrue(self.is_signed_in())


    def test_04_should_not_lock_account_when_one_source_uses_both_identifiers(self):
        """Username and email share one counter, and one address cannot lock."""
        for identifier in ["alice", "alice@example.com"] * services.FAILURES_BEFORE_LOCK:
            self.sign_in(identifier, "wrong")

        self.user.refresh_from_db()
        self.assertFalse(self.user.account_locked)

    def test_05_should_stay_unlocked_when_one_failure_follows_an_unlock(self):
        """The counter restarts after a lock."""
        for attempt in range(services.FAILURES_BEFORE_LOCK):
            self.client.defaults["REMOTE_ADDR"] = f"10.0.0.{attempt % 3}"
            self.sign_in(password="wrong")
        User.objects.filter(pk=self.user.pk).update(account_locked=False)

        self.client.defaults["REMOTE_ADDR"] = "10.0.1.1"
        self.sign_in(password="wrong")

        self.user.refresh_from_db()
        self.assertFalse(self.user.account_locked)

    def test_06_should_block_source_when_admin_login_is_attacked(self):
        """The admin sign-in obeys the same limit."""
        User.objects.filter(pk=self.user.pk).update(is_staff=True)
        url = reverse("admin:login")
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.client.post(url, {"username": "alice", "password": "wrong"})

        self.client.post(url, {"username": "alice", "password": PASSWORD})

        self.assertFalse(self.is_signed_in())

    @override_settings(TRUSTED_PROXY_COUNT=1)
    def test_07_should_separate_clients_when_behind_a_trusted_proxy(self):
        """One client behind the proxy does not block the others."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.client.post(
                reverse("login"), {"username": "alice", "password": "wrong"}, HTTP_X_FORWARDED_FOR="203.0.113.1"
            )

        response = self.client.post(
            reverse("login"), {"username": "alice", "password": PASSWORD}, HTTP_X_FORWARDED_FOR="203.0.113.2"
        )

        self.assertRedirects(response, reverse("home"))


class UserConstraintTests(AuthTestCase):
    """Rules enforced whoever creates the account.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_raise_integrity_error_when_email_differs_only_by_case(self):
        """The database refuses it, not only the form."""
        with self.assertRaises(IntegrityError):
            User.objects.create_user("carol", "ALICE@example.com", PASSWORD)

    def test_02_should_raise_integrity_error_when_username_differs_only_by_case(self):
        """Same rule for usernames."""
        with self.assertRaises(IntegrityError):
            User.objects.create_user("Alice", "carol@example.com", PASSWORD)

    def test_03_should_refuse_when_username_holds_an_at_sign(self):
        """Model validation, used by the admin."""
        user = User(username="a@b.com", email="carol@example.com", password="x")

        with self.assertRaises(ValidationError):
            user.full_clean()


class AccessTests(AuthTestCase):
    """What an anonymous visitor may see, and basic protections.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Pages are protected by default."""
        self.assertRedirects(self.client.get("/"), reverse("login") + "?next=/")

    def test_02_should_answer_when_page_is_public(self):
        """The authentication pages and the health check are open."""
        for name in ["login", "register", "password_reset", "health"]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_03_should_show_user_menu_when_signed_in(self):
        """The toolbar names the account, escaped."""
        self.user.first_name = "<script>"
        self.user.save()
        self.client.force_login(self.user)

        response = self.client.get("/")

        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, "Sign out")

    def test_04_should_refuse_when_csrf_token_is_missing(self):
        """Forms are protected against cross-site requests."""
        client = Client(enforce_csrf_checks=True)

        response = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})

        self.assertEqual(response.status_code, 403)

    def test_05_should_forbid_framing_when_page_is_served(self):
        """Clickjacking protection."""
        self.assertEqual(self.client.get(reverse("login"))["X-Frame-Options"], "DENY")

    def test_06_should_refuse_when_host_is_unknown(self):
        """Host header validation."""
        response = self.client.get(reverse("login"), HTTP_HOST="evil.example.org")

        self.assertEqual(response.status_code, 400)

    def test_07_should_refuse_when_identifier_carries_sql(self):
        """The ORM passes the identifier as a value."""
        self.sign_in("alice' OR '1'='1", "x")

        self.assertFalse(self.is_signed_in())


class ValidatorTests(TestCase):
    """Password complexity.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_accept_when_password_mixes_characters(self):
        """Letter, digit and symbol."""
        validate_password(PASSWORD)

    def test_02_should_refuse_when_symbol_is_missing(self):
        """Two kinds out of three are not enough."""
        with self.assertRaises(ValidationError):
            validate_password("Str0ngpassw0rd")
