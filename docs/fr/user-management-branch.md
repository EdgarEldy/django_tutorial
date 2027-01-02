# 9. Utilisateurs

Branche `feature/user-management`. Avant : [Jetons signés](token-management-branch.md).

**Objectif :** administrer les comptes sans laisser quiconque se nuire ou nuire aux autres.

## Les règles

| Règle | Raison |
|---|---|
| Personne ne verrouille ni ne supprime son propre compte | Ne pas perdre le dernier accès |
| Seuls les superutilisateurs gèrent les superutilisateurs | On ne s'élève pas au-dessus de son niveau |
| Personne ne donne un rôle ayant des droits qu'il n'a pas | Pas d'élévation de privilèges |
| Changer son e-mail demande le mot de passe | L'e-mail reçoit les liens de réinitialisation |

`apps/accounts/selectors.py`

```python
def manageable_accounts(editor):
    """Superuser accounts are left to superusers."""
    accounts = get_user_model()._default_manager.order_by("username")
    return accounts if editor.is_superuser else accounts.filter(is_superuser=False)
```

`apps/accounts/views/user_lock.py`

```python
class UserLockView(PermissionRequiredMixin, View):
    """Lock an account from the user list, by POST only."""

    permission_required = "accounts.change_user"
    locked = True
    success_message = _("The account has been locked.")

    def post(self, request, pk):
        """Never one's own account."""
        account = get_object_or_404(manageable_accounts(request.user), pk=pk)
        if account.pk == request.user.pk:
            messages.error(request, _("You cannot lock your own account."))
        else:
            services.set_account_lock(account, self.locked)
            messages.success(request, self.success_message)
        return redirect("users_index")
```

`locked` est un attribut de classe : la vue de déverrouillage est une sous-classe qui change deux
valeurs.

## Modifier un utilisateur

Le formulaire applique les règles en retirant des choix ou en désactivant des champs. Un champ
`disabled` ignore la valeur envoyée : la protection tient même si quelqu'un fabrique la requête.

`apps/accounts/forms/user_form.py`

```python
class UserForm(forms.ModelForm):
    """Identity, roles and lock of an account, as an administrator sets them.

    Nobody gives or withdraws a role holding permissions they lack, nor renames
    an account holding one, as its email receives the password reset links.
    Nobody changes their own account here: the profile page does.
    """

    roles = forms.ModelMultipleChoiceField(
        Group.objects.none(), required=False, widget=forms.CheckboxSelectMultiple, label=_("Roles")
    )

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "account_locked"]
        labels = {"account_locked": _("Locked")}
        help_texts = {"username": _("Required. 150 characters or fewer. Letters, digits and ./+/-/_ only.")}

    def __init__(self, *args, editor, **kwargs):
        """Offer the roles the editor may give."""
        super().__init__(*args, **kwargs)
        grantable = Group.objects.order_by("name")
        if not editor.is_superuser:
            held = editor.get_all_permissions()
            ids = [
                group.pk
                for group in grantable.prefetch_related("permissions__content_type")
                if all(f"{p.content_type.app_label}.{p.codename}" in held for p in group.permissions.all())
            ]
            grantable = grantable.filter(pk__in=ids)
        self.fields["roles"].queryset = grantable
        current = self.instance.groups.all()
        self.fields["roles"].initial = list(current.filter(pk__in=grantable.values("pk")))
        self.kept = list(current.exclude(pk__in=grantable.values("pk")))
        if self.instance.pk == editor.pk:
            for field in self.fields.values():
                field.disabled = True
        elif self.kept:
            self.fields["username"].disabled = True
            self.fields["email"].disabled = True

    def clean_email(self):
        """Emails are stored in lower case."""
        return self.cleaned_data["email"].lower()

    def _save_m2m(self):
        """Replace the offered roles and keep the others."""
        super()._save_m2m()
        self.instance.groups.set([*self.cleaned_data["roles"], *self.kept])
```

## Modifier son propre profil

`apps/accounts/views/profile.py`

```python
class ProfileView(ModalFormMixin, UpdateView):
    """Change one's own name and email."""

    form_class = ProfileForm
    context_object_name = "account"
    success_url = reverse_lazy("profile")
    modal_title = _("Edit profile")
    submit_label = _("Save changes")
    success_message = _("Your profile has been updated.")

    def get_object(self, queryset=None):
        """A fresh copy: a refused form must not alter `request.user`."""
        return get_user_model()._default_manager.get(pk=self.request.user.pk)
```

L'objet est relu en base : un formulaire refusé modifie l'instance qu'on lui a donnée, et
`request.user` doit rester intact.

## Des pages d'aide sans code

`flatpages` stocke des pages en base, modifiables dans l'administration, et `redirects` associe les
anciens chemins :

`apps/core/views/help_page.py`

```python
@login_not_required
def help_page(request, page):
    """The flatpage stored under /help/."""
    return flatpage(request, url=f"/help/{page}/")
```

## Avant la mise en ligne

```bash
python manage.py check --deploy --settings=config.settings.production
coverage run manage.py test --settings=config.settings.test
coverage report
```

## Et ensuite

Vous avez construit une application complète. Pour vous exercer, ajoutez un fournisseur aux
produits, en suivant [Développement](development.md#ajouter-une-fonctionnalité).
