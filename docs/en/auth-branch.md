# 2. Authentication

Branch `feature/auth`. Previous: [Foundations](core-architecture-branch.md). Next:
[Categories](categories-branch.md).

**Goal:** sign up, sign in, sign out, recover a password, and resist abuse.

Django already provides users, password hashing, sessions and the sign-in views. The work is to
adapt them, not to rewrite them. **Never write password handling yourself.**

## Extending the user

`apps/accounts/models/user.py`

```python
class User(AbstractUser):
    """Django's user, with a unique email and an administrative lock.

    `is_active` plays the part of "enabled". Roles and permissions are
    Django's own groups and permissions.
    """

    email = models.EmailField(_("email address"), unique=True)
    account_locked = models.BooleanField(default=False)

    REQUIRED_FIELDS = ["email"]

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                Lower("username"),
                name="accounts_user_username_ci",
                violation_error_message=_("A user with that username already exists."),
            ),
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci",
                violation_error_message=_("A user with that email already exists."),
            ),
        ]

    def clean(self):
        """A username with an @ could be mistaken for an email."""
        super().clean()
        if "@" in self.username:
            raise ValidationError({"username": _("A username cannot contain the @ character.")})
```

`AbstractUser` keeps everything Django's user has. Two things are added: a unique email, and a lock
an administrator controls. The constraints use `Lower(...)` so that `Alice` and `alice` cannot both
exist, and the **database** enforces it, even if two requests arrive together.

## Signing in by username or email

An **authentication backend** answers one question: which user do these credentials belong to?

`apps/accounts/backends.py`

```python
class AccountBackend(ModelBackend):
    """ModelBackend that accepts the email and refuses locked accounts.

    `user_can_authenticate` is also used to load the user of a session, so a
    lock takes effect on sessions that are already open.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """Return the user matching the identifier and the password, or None."""
        identifier = username or kwargs.get(get_user_model().USERNAME_FIELD)
        if not identifier or password is None:
            return None
        if request is not None and is_blocked(request, identifier):
            raise PermissionDenied
        user = find_user(identifier)
        if user is None:
            # Hash anyway, so that an unknown account takes as long as a wrong password.
            get_user_model()().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        """Add the administrative lock to Django's `is_active` rule."""
        return super().user_can_authenticate(user) and not user.account_locked
```

Two details matter:

- For an unknown account a password is hashed anyway. Otherwise the faster answer would reveal
  which accounts exist.
- `user_can_authenticate` is also used when a session is loaded, so locking an account signs it out
  at its next request.

## Protected by default

The settings enable `LoginRequiredMiddleware`: **every** view needs a signed-in user unless marked
`login_not_required`. Forgetting the decorator hides a page; forgetting a `login_required` would
have exposed it. The safe mistake is the one to prefer.

## The screens

| URL | Content | Access |
|---|---|---|
| `/accounts/register/` | Sign up | Public |
| `/accounts/login/` | Sign in | Public |
| `/accounts/logout/` | Sign out (POST) | Signed in |
| `/accounts/password-reset/` | Forgotten password | Public |

## The registration form

Django provides `UserCreationForm`, which asks for the password twice, applies the validators and
hashes it. The project adds the names and the email:

`apps/accounts/forms/registration_form.py`

```python
class RegistrationForm(UserCreationForm):
    """Sign-up: names, username, email and a password checked by the validators."""

    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "username", "email"]

    def __init__(self, *args, **kwargs):
        """Ask for both names, and do not offer the @ the username refuses."""
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name"):
            self.fields[name].required = True
        self.fields["username"].help_text = _("Required. 150 characters or fewer. Letters, digits and ./+/-/_ only.")

    def clean_username(self):
        """Keep usernames distinct from emails, which also identify an account."""
        username = self.cleaned_data["username"]
        if "@" in username:
            raise forms.ValidationError(_("A username cannot contain the @ character."))
        if get_user_model()._default_manager.filter(username__iexact=username).exists():
            raise forms.ValidationError(_("A user with that username already exists."))
        return username

    def clean_email(self):
        """Refuse an email already used, whatever its case."""
        email = self.cleaned_data["email"].lower()
        if get_user_model()._default_manager.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("A user with that email already exists."))
        return email
```

`clean_<field>` methods run after the basic validation of the field. They return the value to keep,
here the email in lower case. How the account is then activated is the subject of
[chapter 8](token-management-branch.md).

## Sessions and "remember me"

After sign-in, Django stores the user id in a server-side session and gives the browser a cookie.

`apps/accounts/views/login.py`

```python
class LoginView(auth_views.LoginView):
    """Django's sign-in with the project form and "remember me"."""

    form_class = LoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        """Without "remember me" the session ends with the browser."""
        response = super().form_valid(form)
        if not form.cleaned_data["remember_me"]:
            self.request.session.set_expiry(0)
        return response
```

`set_expiry(0)` makes the cookie disappear with the browser.

## Password rules

Django's validators are listed in the settings, and the project adds one:

`apps/accounts/validators.py`

```python
class ComplexityValidator:
    """Require a letter, a digit and a symbol."""

    def validate(self, password, user=None):
        """Raise when one of the three kinds of character is missing."""
        if not (
            any(c.isalpha() for c in password)
            and any(c.isdigit() for c in password)
            and any(not c.isalnum() for c in password)
        ):
            raise ValidationError(self.get_help_text(), code="password_not_complex")

    def get_help_text(self):
        """Sentence shown under the password field."""
        return _("The password needs at least one letter, one digit and one symbol.")
```

A validator only needs `validate` and `get_help_text`.

## Forgotten password

Django's `PasswordReset*` views send a link containing a signed token. No table is needed: the token
is computed from the user's password hash and last login, so it stops working once used.

`apps/accounts/views/password_reset.py`

```python
class PasswordResetView(auth_views.PasswordResetView):
    """Ask for the email of the account whose password was forgotten."""

    form_class = UnlockedPasswordResetForm
    template_name = "accounts/password_reset_form.html"
    email_template_name = "accounts/password_reset_email.txt"
    html_email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"

    def form_valid(self, form):
        """Past the limit, answer the same page but send nothing."""
        if not services.allow_reset_request(self.request, form.cleaned_data["email"]):
            return HttpResponseRedirect(self.get_success_url())
        return super().form_valid(form)
```

The page answers the same whether the email exists or not, and past the limit too.

## Limiting attempts

Failed sign-ins are counted in the **cache**, and Django announces each failure with a **signal**:

`apps/accounts/signals/count_failed_login.py`

```python
@receiver(user_login_failed)
def count_failed_login(sender, credentials, request=None, **kwargs):
    """Record every refused sign-in, wherever it comes from."""
    identifier = credentials.get("username")
    if identifier:
        services.record_failure(request, identifier)
```

`apps/accounts/services/record_failure.py`

```python
def record_failure(request, identifier):
    """Count a failed sign-in and lock the account when several addresses insist.

    A single address is blocked but can never lock the account of someone else.
    """
    if is_blocked(request, identifier):
        return
    _increment(_source_key(request, identifier), ATTEMPT_WINDOW)
    user = find_user(identifier)
    if user is None or user.account_locked:
        return
    counter, seen = _key("account", str(user.pk)), _key("sources", str(user.pk))
    failures = _increment(counter, LOCK_WINDOW)
    sources = cache.get(seen, set()) | {client_address(request)}
    cache.set(seen, sources, LOCK_WINDOW)
    if failures >= FAILURES_BEFORE_LOCK and len(sources) >= SOURCES_BEFORE_LOCK:
        user.account_locked = True
        user.save(update_fields=["account_locked"])
        # Start from zero once an administrator unlocks the account.
        cache.delete_many([counter, seen])
        mail_admins(
            "Account locked",
            f"The account {user.get_username()} was locked after repeated failed sign-ins.",
            fail_silently=True,
        )
```

Why two thresholds? Blocking one address stops a simple attack. Locking the account needs several
addresses, so that one person cannot lock someone else out on purpose.

## Testing it

The test client posts forms without a browser:

`apps/accounts/tests/auth_test_case.py`

```python
class AuthTestCase(TestCase):
    """An account and empty attempt counters."""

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
```

```bash
python manage.py test apps.accounts --settings=config.settings.test
```

## Check your understanding

1. Why is sign-out a POST? *So that a link or an image on another site cannot sign you out.*
2. What happens to an open session when the account is locked? *It ends at the next request.*
