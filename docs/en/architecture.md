# Architecture

This page explains how the code is divided and why. Read [Django from zero](django-basics.md) first
if the words *view*, *model* or *template* are new to you.

## Why divide the code

Django imposes no layout: everything could go in `models.py` and `views.py`. That works for a small
site, until files grow, rules get duplicated and nobody knows where to look. The project follows two
widely used conventions:

- **cookiecutter-django**: configuration apart from the applications, requirements and settings per
  environment;
- the **HackSoft Django Styleguide**: writes in *services*, complex reads in *selectors*.

## The tree

```
django_tutorial/
    manage.py            entry point of the commands
    config/              the project, no business logic
        settings/        base.py, local.py, test.py, production.py
        urls.py          every URL
        env.py           reads .env
        wsgi.py asgi.py  what the web server loads
    apps/
        core/            abstract models, history, middleware, logging, health, help
        accounts/        users, authentication, roles, tokens
        catalog/         categories and products
        customers/       customers
        orders/          orders, dashboard, sales summary
    templates/           base.html, partials/, one folder per application
    static/              css/ and js/
    locale/              translations
    media/               uploaded files (not in Git)
    requirements/        base.txt, local.txt, production.txt
    docker/              Dockerfile
```

`core` depends on no other application; `accounts` and `catalog` build on it; `orders` builds on
`catalog` and `customers`. One dependency goes the other way: the page of a customer, in `customers`,
reads the orders to show their total.

## The layers

| Layer | Answers | Do not put there |
|---|---|---|
| Model | What is stored, and what is always true? | The logic of one screen |
| Manager / QuerySet | Which queries are reused? | Writes with rules |
| Selector | How to read combined data? | Writes |
| Service | How to change data without breaking rules? | HTML pages |
| Form | Is the input valid? | Rules that also apply outside the form |
| View | Who may, what to call, what to show? | Business rules |
| Template | What does the page look like? | Security decisions |
| Signal | What to do in reaction to an event? | The main action |

Not every resource has every layer. Categories have no service: a `ModelForm` is enough, since saving
a category has no special rule. Orders have services, because one write touches several tables and
must respect rules.

## Following a write through the layers

Creating an order, `POST /orders/add/`:

```mermaid
sequenceDiagram
    participant B as Browser
    participant V as OrderCreateView
    participant F as OrderForm and formset
    participant S as save_order
    participant D as PostgreSQL
    B->>V: POST customer and lines
    V->>V: add_order and view_customer permissions
    V->>F: validate
    F-->>V: clean data
    V->>S: save_order(customer, lines, author)
    S->>D: BEGIN, lock the products
    S->>D: INSERT order and lines, compute the total
    S->>D: COMMIT
    V-->>B: redirect to the order
```

The view computes nothing: it turns the form into arguments and turns a `ValidationError` of the
service into a message on the form.

`apps/orders/views/order_form_mixin.py`

```python
def form_valid(self, form):
    """Validate the lines, then let the service write everything."""
    formset = self.get_formset()
    if not formset.is_valid():
        return self.form_invalid(form)
    lines = [
        (data["product"], data["quantity"])
        for data in formset.cleaned_data
        if data and not data.get("DELETE")
    ]
    # The model form has already copied the customer on `self.object`.
    former = self.object if self.object and self.object.pk else None
    try:
        order = services.save_order(
            customer=form.cleaned_data["customer"], lines=lines, author=self.request.user, order=former
        )
    except ValidationError as error:
        form.add_error(None, error)
        return self.form_invalid(form)
    messages.success(self.request, self.success_message)
    return self.done(order.get_absolute_url())
```

## One module per definition

When a module would hold several classes, it becomes a package. `__init__.py` re-exports them, so
imports stay short:

`apps/orders/models/__init__.py`

```python
"""Orders and their lines.
"""
from apps.orders.models.order import Order
from apps.orders.models.order_item import OrderItem
from apps.orders.models.pending_order_manager import PendingOrderManager
from apps.orders.models.pending_order import PendingOrder

__all__ = [
    "Order",
    "OrderItem",
    "PendingOrderManager",
    "PendingOrder",
]
```

You always write `from apps.orders.models import Order`, whatever file holds the class. `views/` and
`models/` are always packages; `urls.py`, `apps.py` and migrations stay where Django expects them.

## The middleware chain

`config/settings/base.py`

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "apps.core.middleware.RequestLoggingMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "apps.core.middleware.TimezoneMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Every view needs a signed-in user unless it is marked login_not_required.
    "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Turns a 404 into the redirect recorded for that path, if any.
    "django.contrib.redirects.middleware.RedirectFallbackMiddleware",
]
```

A request goes down the list, the response comes back up. The order has reasons:

| Middleware | Why there |
|---|---|
| `SecurityMiddleware` | Redirects to HTTPS before any work |
| `RequestLoggingMiddleware` | High up, it times what follows |
| `SessionMiddleware` | Language and user need the session |
| `LocaleMiddleware`, `TimezoneMiddleware` | Set language and time zone before the view |
| `CsrfViewMiddleware` | Refuses a POST without token before the view runs |
| `AuthenticationMiddleware`, then `LoginRequiredMiddleware` | Identify, then require a sign-in |
| `RedirectFallbackMiddleware` | Acts last, on a 404 only |

## Modals without a single-page application

Django renders and validates the forms; JavaScript only carries them.

```mermaid
sequenceDiagram
    participant B as Browser
    participant D as Django view
    B->>D: GET /categories/add/ with X-Modal
    D-->>B: HTML fragment of the form
    B->>D: POST with the CSRF token
    alt refused
        D-->>B: the form with its errors
    else accepted
        D-->>B: 204 and X-Redirect
        B->>D: GET the list
    end
```

Without JavaScript the link opens the same URL as a full page: this is **progressive enhancement**.
The server side is `ModalMixin`, explained in
[Foundations](core-architecture-branch.md#reusable-views-for-modals).

## Security, cache and files

| Topic | Choice |
|---|---|
| Access | Sign-in required everywhere except views marked `login_not_required`; permissions per view |
| CSRF, XSS, SQL injection | Django token, template escaping, ORM and parameters |
| Uploaded files | Validated on content, served by a view checking rights |
| Logs | Method, path, status, duration; no bodies, headers or tokens; JSON in production |
| Dates | Stored in UTC, shown in the browser's time zone |

What is cached, and what invalidates it:

| Value | Invalidation |
|---|---|
| Product statistics and descriptions | Signals when a product is saved or deleted |
| Dashboard figures | Signals of orders, customers, products and categories |
| Feed and sitemap | Expiry after five minutes |
