# 9. Users

Branch `feature/user-management`. Previous: [Signed tokens](token-management-branch.md).

**Goal:** administer accounts without letting anyone harm themselves or others.

## The rules

| Rule | Why |
|---|---|
| Nobody locks or deletes their own account | Avoid losing the last access |
| Only superusers manage superusers | No climbing above your level |
| Nobody gives a role holding rights they lack | No privilege escalation |
| Changing your email asks for your password | The email receives reset links |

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

`locked` is a class attribute, so the unlock view is a subclass changing two values.

## Editing a user

The form applies the rules by removing choices or disabling fields. A `disabled` field ignores the
submitted value, so the protection holds even if someone forges the request.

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

## Editing your own profile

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

The object is reloaded from the database: a form that fails validation modifies the instance it was
given, and `request.user` must stay intact.

## Help pages without code

`flatpages` stores pages in the database, edited in the admin, and `redirects` maps old paths:

`apps/core/views/help_page.py`

```python
@login_not_required
def help_page(request, page):
    """The flatpage stored under /help/."""
    return flatpage(request, url=f"/help/{page}/")
```

## Before going live

```bash
python manage.py check --deploy --settings=config.settings.production
coverage run manage.py test --settings=config.settings.test
coverage report
```

## What to do next

You have built a complete application. To practise, add a supplier to products, following
[Development](development.md#adding-a-feature).
