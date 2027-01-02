# 8. Jetons signés

Branche `feature/token-management`. Avant : [Rôles et permissions](roles-permissions-branch.md).
Après : [Utilisateurs](user-management-branch.md).

**Objectif :** des liens qui prouvent quelque chose, sans rien stocker.

## L'idée

Un **jeton signé** contient des données et une signature calculée avec `SECRET_KEY`. Le serveur peut
vérifier qu'il n'a pas été modifié, et quel âge il a. Signé ne veut pas dire chiffré : n'y mettez
pas de secret.

## L'activation de compte

L'inscription crée désormais un compte inactif :

`apps/accounts/services/register_account.py`

```python
def register_account(request, form):
    """Save the account inactive, give it its role and email it once committed."""
    with transaction.atomic():
        user = form.save(commit=False)
        user.is_active = False
        user.save()
        roles.give_default_role(user)
        transaction.on_commit(lambda: send_activation_email(request, user), robust=True)
    return user
```

Le jeton reprend le générateur de réinitialisation de Django, en ajoutant `is_active` : activer le
compte invalide le lien.

`apps/accounts/tokens.py`

```python
class ActivationTokenGenerator(PasswordResetTokenGenerator):
    """Signed with `SECRET_KEY`, so no table; dead as soon as the account is active.

    It expires after `PASSWORD_RESET_TIMEOUT`.
    """

    key_salt = "apps.accounts.tokens.ActivationTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        """Add `is_active` to what Django hashes."""
        return f"{super()._make_hash_value(user, timestamp)}{user.is_active}"
```

`apps/accounts/services/activate_account.py`

```python
def activate_account(uidb64, token):
    """Activate and return True; False for a forged, expired or used link."""
    user = find_pending_account(uidb64)
    if user is None or not activation_token.check_token(user, token):
        return False
    user.is_active = True
    # Dated as a first sign-in: the link and "send a new link" stay dead even if
    # the account is deactivated again.
    user.last_login = timezone.now()
    user.save(update_fields=["is_active", "last_login"])
    return True
```

## Un e-mail en deux versions

`apps/accounts/services/send_activation_email.py`

```python
def send_activation_email(request, user):
    """Send the activation link, in text and HTML."""
    path = reverse("activate", args=[urlsafe_base64_encode(force_bytes(user.pk)), activation_token.make_token(user)])
    context = {"user": user, "link": request.build_absolute_uri(path)}
    subject = render_to_string("accounts/activation_subject.txt", context).strip()
    message = EmailMultiAlternatives(subject, render_to_string("accounts/activation_email.txt", context), to=[user.email])
    message.attach_alternative(render_to_string("accounts/activation_email.html", context), "text/html")
    message.send()
```

Les logiciels qui n'affichent pas le HTML utilisent la version texte.

## Un lien de téléchargement temporaire

`apps/catalog/datasheet_token.py`

```python
def datasheet_token(product):
    """Token naming the product; `signing.loads` refuses it once altered or old."""
    return signing.dumps(product.pk, salt=DATASHEET_SALT)
```

`apps/catalog/views/shared_datasheet.py`

```python
@login_not_required
@require_GET
def shared_datasheet(request, token):
    """The link works for a day, even for a withdrawn product."""
    try:
        pk = signing.loads(token, salt=DATASHEET_SALT, max_age=DATASHEET_LINK_AGE)
    except signing.BadSignature as error:
        raise Http404("This link is invalid or has expired.") from error
    return datasheet_response(get_object_or_404(Product, pk=pk))
```

Le **sel** sépare les usages : un jeton créé pour une fiche technique ne sert à rien d'autre.

## Quel outil choisir

| Besoin | Outil |
|---|---|
| Lien lié à l'état d'un utilisateur, à usage unique | `PasswordResetTokenGenerator` |
| Lien portant une valeur, avec une durée de vie | `django.core.signing` |
| Révocable à tout moment | Une table en base (inutile ici) |

## Essayer

Inscrivez-vous, ouvrez le lien dans MailHog, puis ouvrez-le une seconde fois : il ne fonctionne plus.
