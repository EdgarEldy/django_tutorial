# 8. Signed tokens

Branch `feature/token-management`. Previous: [Roles and permissions](roles-permissions-branch.md). Next:
[Users](user-management-branch.md).

**Goal:** links that prove something, without storing anything.

## The idea

A **signed token** contains data and a signature computed with `SECRET_KEY`. The server can check it
was not altered, and how old it is. Signed is not encrypted: do not put secrets inside.

## Account activation

Registration now creates an inactive account:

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

The token reuses Django's password reset generator, adding `is_active`, so that activating the
account invalidates the link:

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

## An email in two versions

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

Clients that do not show HTML use the text version.

## A temporary download link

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

The **salt** separates uses: a token made for a datasheet cannot be used for anything else.

## Which tool when

| Need | Tool |
|---|---|
| Link tied to a user's state, single use | `PasswordResetTokenGenerator` |
| Link carrying a value, with an age limit | `django.core.signing` |
| Revocable at any time | A database table (not needed here) |

## Try it

Register, open the link in MailHog, then open it a second time: it no longer works.
