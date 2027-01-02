# Development

## Tests

Django creates a temporary database, runs each test in a transaction, and rolls it back.

```bash
python manage.py test --settings=config.settings.test                  # everything
python manage.py test apps.orders --settings=config.settings.test      # one application
python manage.py test --settings=config.settings.test --parallel 4
coverage run manage.py test --settings=config.settings.test
coverage report
```

The test settings use a fast password hasher and keep emails in memory (`django.core.mail.outbox`).

A test has three parts: prepare, act, check.

`apps/accounts/tests/test_login.py`

```python
def test_04_should_refuse_when_account_is_locked(self):
    """A locked account cannot sign in."""
    User.objects.filter(pk=self.user.pk).update(account_locked=True)

    self.sign_in()

    self.assertFalse(self.is_signed_in())
```

## Adding a feature

Example: suppliers.

1. **Model** in `apps/catalog/models/`, inheriting `TimeStampedModel`, with constraints.
2. **Migration:** `python manage.py makemigrations`, read it, then `migrate`.
3. **Form:** a `ModelForm` with explicit `fields`.
4. **Service** if the write has rules; **selector** if the read is complex.
5. **Views:** generic views with `PermissionRequiredMixin` and the modal mixins.
6. **URLs**, with names.
7. **Templates** extending `base.html`, and a menu entry.
8. **Permissions:** add the model to `MANAGED_MODELS` (`apps/accounts/roles/managed_permissions.py`) and
   give its rights to the `ADMIN` role in a data migration.
9. **Tests:** success, validation, anonymous, without permission, unknown object.
10. Before finishing:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --settings=config.settings.test
```

## Conventions

- Application with pages, views and templates; no REST API.
- No business logic in views: writes in services, complex reads in selectors, constraints in models.
- Every module, class and function has a docstring in English.
- The author header ends the module docstring, once per file, never in class docstrings.
- URLs are named and end with a slash. A change is always a POST with a CSRF token.
- Migrations are committed with the model change.
- Tests are named `test_NN_should_<outcome>_when_<condition>`; `NN` restarts at 01 in each class.
- Commits follow Conventional Commits: `type(scope): short imperative summary`.

## Branches

| Branch | Role |
|---|---|
| `master` | Stable code, merged from `develop` only |
| `develop` | Integration |
| `feature/*` | One step of the tutorial each, merged in cascade |

Order of the cascade: `core-architecture`, `auth`, `categories`, `products`, `customers`, `orders`,
`roles-permissions`, `token-management`, `user-management`. `master` is never merged into a feature
branch.
