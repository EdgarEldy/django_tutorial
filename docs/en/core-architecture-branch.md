# 1. Foundations

Branch `feature/core-architecture`. Previous: [Django from zero](django-basics.md). Next:
[Authentication](auth-branch.md).

**Goal:** a project that starts, is configured per environment, has a layout, and offers the pieces
every later feature reuses.

## One settings module per environment

Development wants debugging and fake email. Production wants secrets from the environment and strict
security. Putting both in one file with `if` statements gets unreadable, so each has its module.

`config/settings/production.py`

```python
DEBUG = False
# No default on purpose: the application must not start without them.
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
DATABASES["default"]["PASSWORD"] = os.environ["DB_PASSWORD"]  # noqa: F405
```

`os.environ["SECRET_KEY"]` raises an error when the variable is missing. That is intended: an
application that starts with a default secret in production is worse than one that does not start.

## The custom user model comes first

`config/settings/base.py`

```python
# Must be set before the first migration, which is why it belongs to the core.
AUTH_USER_MODEL = "accounts.User"
```

Django ships a `User` model, but replacing it after the first migration is painful, because many
tables point to it. Declaring your own on day one costs nothing.

## An abstract model for shared columns

`apps/core/models/time_stamped_model.py`

```python
class TimeStampedModel(models.Model):
    """Abstract base adding audit columns to any model."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

`abstract = True` creates no table: each child model gets the two columns in its own table.
`auto_now_add` is set at creation, `auto_now` at each `save()`. Note that `QuerySet.update()` does
not call `save()`, so it does not refresh `updated_at`.

## Writing a middleware

A middleware is a class receiving the next step of the chain, called for every request.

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

- Code before `self.get_response(request)` runs on the way in, code after on the way out.
- Bodies and headers are never logged: they contain passwords and cookies.
- A URL holding a token is logged as its pattern, so the secret does not reach the logs.

Order matters. The logging middleware is near the top so that it measures everything below it.

## Reusable views for modals

Every resource needs the same thing: show a form in a modal, or as a full page without JavaScript.
A **mixin** adds that behaviour to Django's generic views.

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

The script sends the header `X-Modal: 1`. The view then returns only the form (a *fragment*), and
answers a success with status 204 and the address to load.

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

Because of Python's method resolution order, the mixin is written **before** the generic view:
`class CategoryCreateView(PermissionRequiredMixin, ModalFormMixin, CreateView)`.

Deleting works the same way, and handles an object still in use:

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

## A health check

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

It runs a real query, so it fails when the database is down.

## Try it

```bash
curl -i http://localhost:8000/health/
python manage.py test apps.core --settings=config.settings.test
```

Watch the server output: one line per request.

## Check your understanding

1. Why is `AUTH_USER_MODEL` set before any migration? *Many tables reference the user; changing it
   later means rewriting migrations.*
2. What does a modal request receive after a successful POST? *204 with `X-Redirect`.*
