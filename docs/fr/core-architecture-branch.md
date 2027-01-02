# 1. Les fondations

Branche `feature/core-architecture`. Avant : [Django de zéro](django-basics.md). Après :
[Authentification](auth-branch.md).

**Objectif :** un projet qui démarre, configuré par environnement, avec une mise en page et les
briques que toutes les fonctionnalités réutiliseront.

## Un module de réglages par environnement

Le développement veut le débogage et de faux e-mails. La production veut des secrets venus de
l'environnement et une sécurité stricte. Mêler les deux avec des `if` devient illisible : chacun a
son module.

`config/settings/production.py`

```python
DEBUG = False
# No default on purpose: the application must not start without them.
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
DATABASES["default"]["PASSWORD"] = os.environ["DB_PASSWORD"]  # noqa: F405
```

`os.environ["SECRET_KEY"]` lève une erreur quand la variable manque. C'est voulu : une application
qui démarre en production avec un secret par défaut est pire qu'une application qui ne démarre pas.

## L'utilisateur personnalisé vient en premier

`config/settings/base.py`

```python
# Must be set before the first migration, which is why it belongs to the core.
AUTH_USER_MODEL = "accounts.User"
```

Django fournit un modèle `User`, mais le remplacer après la première migration est pénible, car de
nombreuses tables pointent dessus. Déclarer le sien dès le premier jour ne coûte rien.

## Un modèle abstrait pour les colonnes communes

`apps/core/models/time_stamped_model.py`

```python
class TimeStampedModel(models.Model):
    """Abstract base adding audit columns to any model."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

`abstract = True` ne crée aucune table : chaque modèle enfant reçoit les deux colonnes dans la
sienne. `auto_now_add` est fixé à la création, `auto_now` à chaque `save()`. Attention :
`QuerySet.update()` n'appelle pas `save()`, il ne rafraîchit donc pas `updated_at`.

## Écrire un middleware

Un middleware est une classe qui reçoit l'étape suivante de la chaîne, appelée à chaque requête.

`apps/core/middleware/request_logging_middleware.py`

```python
class RequestLoggingMiddleware:
    """Log method, path, status and duration of each request.

    Bodies, query strings, headers and URL tokens are left out: they can carry secrets.
    """

    def __init__(self, get_response):
        """Keep the next step of the chain; Django calls this once, at start."""
        self.get_response = get_response

    def __call__(self, request):
        """Time the request, pass it on, then log the outcome."""
        started = time.perf_counter()
        response = self.get_response(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        match = request.resolver_match
        # A token in the URL is a secret: log the route pattern instead of the path.
        path = f"/{match.route}" if match and "token" in match.kwargs else request.path
        logger.info(
            "%s %s -> %s in %.1f ms",
            request.method,
            path,
            response.status_code,
            elapsed_ms,
        )
        return response
```

- Le code avant `self.get_response(request)` s'exécute à l'aller, celui d'après au retour.
- Les corps et les en-têtes ne sont jamais journalisés : ils contiennent mots de passe et cookies.
- Une URL portant un jeton est journalisée sous son motif : le secret n'atteint pas les journaux.

L'ordre compte. Ce middleware est placé haut pour mesurer tout ce qui se trouve en dessous.

## Des vues réutilisables pour les modales

Chaque ressource a le même besoin : afficher un formulaire dans une modale, ou en page complète sans
JavaScript. Un **mixin** ajoute ce comportement aux vues génériques de Django.

`apps/core/mixins/modal_mixin.py`

```python
class ModalMixin:
    """Serve a view either inside the modal or as a full page.

    A request carrying the `X-Modal` header receives an HTML fragment. After a
    success it receives 204 with `X-Redirect`, and the script loads that page.
    """

    fragment_template_name = "partials/form_fragment.html"
    page_template_name = "partials/form_page.html"
    success_message = ""

    @property
    def is_modal(self):
        """Tell whether the request comes from the modal."""
        return self.request.headers.get("X-Modal") == "1"

    def get_template_names(self):
        """Fragment for the modal, page otherwise."""
        return [self.fragment_template_name if self.is_modal else self.page_template_name]

    def done(self, url):
        """Answer a successful POST in the way the caller expects."""
        if self.is_modal:
            return HttpResponse(status=204, headers={"X-Redirect": str(url)})
        return HttpResponseRedirect(url)
```

Le script envoie l'en-tête `X-Modal: 1`. La vue ne renvoie alors que le formulaire (un *fragment*),
et répond à un succès par un statut 204 avec l'adresse à charger.

`apps/core/mixins/modal_form_mixin.py`

```python
class ModalFormMixin(ModalMixin):
    """Create or update form shown in the modal."""

    modal_title = ""
    submit_label = _("Save")

    def get_context_data(self, **kwargs):
        """Give the fragment its title, button and cancel link."""
        return super().get_context_data(
            modal_title=self.modal_title,
            submit_label=self.submit_label,
            cancel_url=self.get_cancel_url(),
            **kwargs,
        )

    def get_cancel_url(self):
        """The list the form was opened from."""
        return str(self.success_url)

    def form_valid(self, form):
        """Save, leave a message and close the modal."""
        self.object = form.save()
        messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())
```

À cause de l'ordre de résolution des méthodes de Python, le mixin s'écrit **avant** la vue
générique : `class CategoryCreateView(PermissionRequiredMixin, ModalFormMixin, CreateView)`.

La suppression fonctionne de même, et gère un objet encore utilisé :

`apps/core/mixins/modal_delete_mixin.py`

```python
class ModalDeleteMixin(ModalMixin):
    """Confirmation of a deletion, shared by every resource.

    An object still referenced elsewhere is kept and the user is told why.
    """

    fragment_template_name = "partials/confirm_fragment.html"
    page_template_name = "partials/confirm_page.html"
    modal_title = _("Delete")
    protected_message = _("This item is still used and cannot be deleted.")

    def get_context_data(self, **kwargs):
        """Give the confirmation its title and cancel link."""
        return super().get_context_data(
            modal_title=self.modal_title, cancel_url=str(self.success_url), **kwargs
        )

    def form_valid(self, form):
        """Delete on POST, unless the database protects the object."""
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(self.request, self.protected_message)
        else:
            messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())
```

## Un contrôle de santé

`apps/core/views/health.py`

```python
@login_not_required
@require_GET
def health(request):
    """Answer only when the application and its database work."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")
```

Il exécute une vraie requête : il échoue donc quand la base est indisponible.

## Essayer

```bash
curl -i http://localhost:8000/health/
python manage.py test apps.core --settings=config.settings.test
```

Observez la sortie du serveur : une ligne par requête.

## Vérifiez vos acquis

1. Pourquoi `AUTH_USER_MODEL` est-il défini avant toute migration ? *De nombreuses tables
   référencent l'utilisateur ; le changer ensuite oblige à réécrire les migrations.*
2. Que reçoit une modale après un POST réussi ? *Un 204 avec `X-Redirect`.*
