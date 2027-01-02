# 2. Authentification

Branche `feature/auth`. Avant : [Les fondations](core-architecture-branch.md). Après :
[Catégories](categories-branch.md).

**Objectif :** inscription, connexion, déconnexion, récupération du mot de passe, et résistance aux
abus.

Django fournit déjà les utilisateurs, le hachage des mots de passe, les sessions et les vues de
connexion. Le travail consiste à les adapter, pas à les réécrire. **N'écrivez jamais vous-même la
gestion des mots de passe.**

## Étendre l'utilisateur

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

`AbstractUser` conserve tout ce qu'a l'utilisateur de Django. On ajoute deux choses : un e-mail
unique et un verrou piloté par l'administrateur. Les contraintes utilisent `Lower(...)` pour que
`Alice` et `alice` ne puissent pas coexister, et c'est la **base** qui l'impose, même si deux
requêtes arrivent en même temps.

## Se connecter par nom d'utilisateur ou e-mail

Un **backend d'authentification** répond à une question : à quel utilisateur appartiennent ces
identifiants ?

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

Deux détails comptent :

- Pour un compte inconnu, un mot de passe est haché quand même. Sinon la réponse plus rapide
  révélerait quels comptes existent.
- `user_can_authenticate` sert aussi au chargement d'une session : verrouiller un compte le
  déconnecte à sa requête suivante.

## Protégé par défaut

Les réglages activent `LoginRequiredMiddleware` : **toute** vue exige un utilisateur connecté, sauf
si elle porte `login_not_required`. Oublier ce décorateur cache une page ; oublier un
`login_required` l'aurait exposée. Mieux vaut l'erreur sans danger.

## Les écrans

| URL | Contenu | Accès |
|---|---|---|
| `/accounts/register/` | Inscription | Public |
| `/accounts/login/` | Connexion | Public |
| `/accounts/logout/` | Déconnexion (POST) | Connecté |
| `/accounts/password-reset/` | Mot de passe oublié | Public |

## Le formulaire d'inscription

Django fournit `UserCreationForm`, qui demande le mot de passe deux fois, applique les validateurs et
le hache. Le projet ajoute les noms et l'e-mail :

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

Les méthodes `clean_<champ>` s'exécutent après la validation de base du champ. Elles renvoient la
valeur à conserver, ici l'e-mail en minuscules. Comment le compte est ensuite activé est le sujet du
[chapitre 8](token-management-branch.md).

## Sessions et « se souvenir de moi »

Après la connexion, Django garde l'identifiant de l'utilisateur dans une session côté serveur et
donne un cookie au navigateur.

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

`set_expiry(0)` fait disparaître le cookie à la fermeture du navigateur.

## Règles de mot de passe

Les validateurs de Django sont déclarés dans les réglages, et le projet en ajoute un :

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

Un validateur n'a besoin que de `validate` et `get_help_text`.

## Mot de passe oublié

Les vues `PasswordReset*` de Django envoient un lien contenant un jeton signé. Aucune table n'est
nécessaire : le jeton est calculé à partir du mot de passe haché et de la dernière connexion, il
cesse donc de fonctionner une fois utilisé.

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

La page répond la même chose que l'adresse existe ou non, et même au-delà de la limite.

## Limiter les tentatives

Les échecs sont comptés dans le **cache**, et Django annonce chacun par un **signal** :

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

Pourquoi deux seuils ? Bloquer une adresse arrête une attaque simple. Verrouiller le compte exige
plusieurs adresses, pour qu'une personne seule ne puisse pas bloquer quelqu'un d'autre exprès.

## Tester

Le client de test envoie des formulaires sans navigateur :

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

## Vérifiez vos acquis

1. Pourquoi la déconnexion est-elle un POST ? *Pour qu'un lien ou une image d'un autre site ne
   puisse pas vous déconnecter.*
2. Qu'arrive-t-il à une session ouverte quand le compte est verrouillé ? *Elle prend fin à la
   requête suivante.*
