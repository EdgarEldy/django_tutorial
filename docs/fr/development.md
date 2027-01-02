# Développement

## Tests

Django crée une base temporaire, exécute chaque test dans une transaction, puis l'annule.

```bash
python manage.py test --settings=config.settings.test                  # tout
python manage.py test apps.orders --settings=config.settings.test      # une application
python manage.py test --settings=config.settings.test --parallel 4
coverage run manage.py test --settings=config.settings.test
coverage report
```

Les réglages de test utilisent un hachage rapide et gardent les e-mails en mémoire
(`django.core.mail.outbox`).

Un test comporte trois temps : préparer, agir, vérifier.

`apps/accounts/tests/test_login.py`

```python
def test_04_should_refuse_when_account_is_locked(self):
    """A locked account cannot sign in."""
    User.objects.filter(pk=self.user.pk).update(account_locked=True)

    self.sign_in()

    self.assertFalse(self.is_signed_in())
```

## Ajouter une fonctionnalité

Exemple : des fournisseurs.

1. **Modèle** dans `apps/catalog/models/`, héritant de `TimeStampedModel`, avec ses contraintes.
2. **Migration :** `python manage.py makemigrations`, relisez-la, puis `migrate`.
3. **Formulaire :** un `ModelForm` avec des `fields` explicites.
4. **Service** si l'écriture a des règles ; **sélecteur** si la lecture est complexe.
5. **Vues :** des vues génériques avec `PermissionRequiredMixin` et les mixins de modale.
6. **URL**, nommées.
7. **Templates** qui étendent `base.html`, et une entrée de menu.
8. **Permissions :** ajoutez le modèle à `MANAGED_MODELS` (`apps/accounts/roles/managed_permissions.py`) et
   donnez ses droits au rôle `ADMIN` par une migration de données.
9. **Tests :** succès, validation, anonyme, sans permission, objet inconnu.
10. Avant de terminer :

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --settings=config.settings.test
```

## Conventions

- Application avec pages, vues et templates ; pas d'API REST.
- Aucune logique métier dans les vues : les écritures dans les services, les lectures complexes
  dans les sélecteurs, les contraintes dans les modèles.
- Chaque module, classe et fonction a une docstring en anglais.
- L'en-tête d'auteur termine la docstring du module, une fois par fichier, jamais celles des classes.
- Les URL sont nommées et se terminent par une barre oblique. Une modification est toujours un POST
  avec un jeton CSRF.
- Les migrations sont commitées avec le changement de modèle.
- Les tests s'appellent `test_NN_should_<outcome>_when_<condition>` ; `NN` repart à 01 dans chaque
  classe.
- Les commits suivent Conventional Commits : `type(scope): résumé impératif court`, en anglais.

## Branches

| Branche | Rôle |
|---|---|
| `master` | Code stable, fusionné depuis `develop` uniquement |
| `develop` | Intégration |
| `feature/*` | Une étape du tutoriel chacune, fusionnées en cascade |

Ordre de la cascade : `core-architecture`, `auth`, `categories`, `products`, `customers`, `orders`,
`roles-permissions`, `token-management`, `user-management`. `master` n'est jamais fusionnée dans une
branche de fonctionnalité.
