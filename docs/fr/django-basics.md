# Django de zéro

## Projet et applications

Un **projet** Django est la configuration d'un site : ses réglages et ses URL racines. Ici, c'est le
paquet `config/`. Une **application** est un paquet Python qui porte un domaine : ses modèles, vues,
URL, migrations et tests. Ce projet a `core`, `accounts`, `catalog`, `customers` et `orders` sous
`apps/`.

Django ne connaît que les applications déclarées dans les réglages :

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

Les entrées `django.contrib.*` sont les applications livrées avec Django : authentification,
administration, sessions, messages, etc.

## Modèle, vue, template

Django appelle son schéma **MVT**.

| Élément | Question à laquelle il répond | Exemple |
|---|---|---|
| Modèle | Que stocke-t-on, et qu'est-ce qui est toujours vrai ? | `Category` |
| Vue | Que se passe-t-il quand on demande cette URL ? | `CategoryListView` |
| Template | À quoi ressemble la page ? | `catalog/category_list.html` |

Un **formulaire** se place entre la requête et le modèle : il valide ce que le visiteur a saisi.

## Le trajet d'une requête

Suivons `GET /categories/?search=drink`.

**1. Les middlewares** enveloppent chaque requête. Chacun peut agir avant la vue et après : ouvrir la
session, identifier l'utilisateur, vérifier le jeton CSRF.

**2. La résolution d'URL.** Django lit la configuration racine et retient le premier motif qui
correspond :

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

`include` délègue tout ce qui commence par un préfixe à l'application :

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

Le `name` d'une URL permet au code et aux templates de la désigner (`reverse("categories_index")`,
`{% url 'categories_index' %}`) : le chemin ne se change qu'à un seul endroit.

**3. La vue** lit la requête et prépare les données :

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

Rien ici n'écrit de SQL ni de HTML. `ListView` est une **vue générique** : Django sait déjà lister
des objets et les paginer, vous ne redéfinissez que ce qui diffère.

**4. L'ORM** traduit le Python en SQL. Un queryset est **paresseux** : `filter` et `order_by` ne font
que construire la requête ; la base n'est interrogée que lorsque le template parcourt le résultat.

**5. Le template** produit le HTML, et la réponse repasse par les middlewares.

## Des réglages par environnement

`base.py` contient le commun. `local.py`, `test.py` et `production.py` l'importent et changent ce qui
diffère. La variable `DJANGO_SETTINGS_MODULE`, ou l'option `--settings`, en choisit un.

## Les commandes à connaître

| Commande | Effet |
|---|---|
| `python manage.py runserver` | Serveur de développement, rechargé à chaque changement |
| `python manage.py makemigrations` | Écrit la migration correspondant aux changements de modèles |
| `python manage.py migrate` | Applique les migrations à la base |
| `python manage.py shell` | Invite Python avec Django chargé |
| `python manage.py test` | Lance les tests sur une base temporaire |

Essayez l'ORM dans le shell :

```python
from apps.catalog.models import Category
queryset = Category.objects.search("drink")   # aucune requête pour l'instant
print(queryset.query)                         # le SQL qui serait exécuté
list(queryset)                                # maintenant il s'exécute
```
