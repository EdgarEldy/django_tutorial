# Django from zero

## Project and applications

A Django **project** is the configuration of one website: its settings and its root URLs. Here it is
the `config/` package. An **application** is a Python package holding one domain: its models, views,
URLs, migrations and tests. This project has `core`, `accounts`, `catalog`, `customers` and `orders`
under `apps/`.

Django only knows the applications listed in the settings:

`config/settings/base.py`

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "django.contrib.humanize",
    "django.contrib.sites",
    "django.contrib.flatpages",
    "django.contrib.redirects",
    "django.contrib.sitemaps",
    "apps.core",
    "apps.accounts",
    "apps.catalog",
    "apps.customers",
    "apps.orders",
]
```

The `django.contrib.*` entries are applications shipped with Django: authentication, admin,
sessions, messages and so on.

## Model, view, template

Django calls its pattern **MVT**.

| Part | Question it answers | Example |
|---|---|---|
| Model | What is stored, and what is always true about it? | `Category` |
| View | What happens when this URL is requested? | `CategoryListView` |
| Template | What does the page look like? | `catalog/category_list.html` |

A **form** sits between the request and the model: it validates what the visitor typed.

## The life of a request

Follow `GET /categories/?search=drink`.

**1. Middleware** wraps every request. Each one can act before the view and after it: open the
session, identify the user, check the CSRF token.

**2. URL resolver.** Django reads the root URL configuration and finds the first matching pattern:

`config/urls.py`

```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("i18n/setlang/", login_not_required(set_language), name="set_language"),
    path("accounts/", include("apps.accounts.urls")),
    path("", include("apps.accounts.role_urls")),
    path("", include("apps.accounts.user_urls")),
    path("help/<slug:page>/", help_page, name="help_page"),
    path("categories/", include("apps.catalog.urls")),
    path("products/", include("apps.catalog.product_urls")),
```

`include` delegates everything under a prefix to the application:

`apps/catalog/urls.py`

```python
urlpatterns = [
    path("", views.CategoryListView.as_view(), name="categories_index"),
    path("add/", views.CategoryCreateView.as_view(), name="categories_add"),
    path("<int:pk>/", views.CategoryDetailView.as_view(), name="categories_detail"),
    path("export/", views.export_categories, name="categories_export"),
    path("<int:pk>/edit/", views.CategoryUpdateView.as_view(), name="categories_edit"),
    path("<int:pk>/delete/", views.CategoryDeleteView.as_view(), name="categories_delete"),
]
```

The `name` of a URL lets code and templates refer to it (`reverse("categories_index")`,
`{% url 'categories_index' %}`) so that a path can change in one place only.

**3. The view** reads the request and prepares the data:

`apps/catalog/views/category_list.py`

```python
@method_decorator(login_not_required, name="dispatch")
class CategoryListView(ListView):
    """Public list with search and pagination."""

    model = Category
    paginate_by = 10
    context_object_name = "categories"

    def get_queryset(self):
        """Apply the search term and count the products of each row."""
        queryset = super().get_queryset().search(self.request.GET.get("search", ""))
        only_active = not self.request.user.has_perm("catalog.change_product")
        return queryset.with_product_count(only_active).order_by("category_name")

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)
```

Nothing here writes SQL or HTML. `ListView` is a **generic view**: Django already knows how to list
objects and paginate them, and you override only what differs.

**4. The ORM** turns Python into SQL. A queryset is **lazy**: `filter` and `order_by` only build the
query; the database is reached when the template loops over the result.

**5. The template** renders HTML, and the response goes back through the middleware.

## Settings per environment

`base.py` holds what is common. `local.py`, `test.py` and `production.py` import it and change what
differs. The variable `DJANGO_SETTINGS_MODULE`, or the `--settings` option, chooses one.

## The commands you will use

| Command | What it does |
|---|---|
| `python manage.py runserver` | Development server, reloads on change |
| `python manage.py makemigrations` | Writes the migration matching your model changes |
| `python manage.py migrate` | Applies migrations to the database |
| `python manage.py shell` | Python prompt with Django loaded |
| `python manage.py test` | Runs the tests on a temporary database |

Try the ORM in the shell:

```python
from apps.catalog.models import Category
queryset = Category.objects.search("drink")   # no query yet
print(queryset.query)                         # the SQL that would run
list(queryset)                                # now it runs
```
