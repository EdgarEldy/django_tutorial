# 3. Catégories

Branche `feature/categories`. Avant : [Authentification](auth-branch.md). Après :
[Produits](products-branch.md).

**Objectif :** une première ressource complète : lister, chercher, créer, modifier, supprimer,
exporter.

Suivez cet ordre pour toute ressource : modèle, migration, formulaire, vue, URL, template, tests.

## Le modèle

`apps/catalog/models/category.py`

```python
class Category(TimeStampedModel):
    """A family of products."""

    category_name = models.CharField(_("category name"), max_length=255)

    objects = CategoryQuerySet.as_manager()

    class Meta:
        ordering = ["category_name"]
        verbose_name = _("category")
        verbose_name_plural = _("categories")
        permissions = [("export_category", "Can export categories")]
        constraints = [
            models.UniqueConstraint(
                Lower("category_name"),
                name="catalog_category_name_ci",
                violation_error_message=_("Category with this category name already exists."),
            ),
        ]

    def __str__(self):
        """The name identifies a category for people."""
        return self.category_name

    def get_absolute_url(self):
        """Page of the category and its products."""
        return reverse("categories_detail", args=[self.pk])
```

- Un **champ** devient une colonne. `_("category name")` rend le libellé traduisible.
- `ordering` trie toutes les requêtes par défaut, ce qui stabilise la pagination.
- `__str__` est ce qu'affichent l'administration et les listes déroulantes.

Créer et appliquer la migration :

```bash
python manage.py makemigrations catalog
python manage.py sqlmigrate catalog 0001   # voir le SQL
python manage.py migrate
```

Les migrations sont commitées : elles forment l'historique du schéma.

## Un queryset à soi

`apps/catalog/managers/category_query_set.py`

```python
def search(self, term):
    """Categories whose name contains the term; all of them when it is empty."""
    term = term.replace("\x00", "").strip()
    return self.filter(category_name__icontains=term) if term else self
```

Avec `objects = CategoryQuerySet.as_manager()`, on écrit `Category.objects.search("dr")`, et la
logique de la requête a un seul emplacement.

## Le formulaire

`apps/catalog/forms/category_form.py`

```python
class CategoryForm(forms.ModelForm):
    """Create and edit a category."""

    class Meta:
        model = Category
        fields = ["category_name"]
        widgets = {"category_name": forms.TextInput(attrs={"placeholder": "e.g. Electronics"})}
```

Un `ModelForm` tire ses champs et sa validation du modèle, contrainte d'unicité comprise. Seuls les
champs listés peuvent être écrits : n'utilisez jamais `fields = "__all__"` sur une saisie publique.

## Les vues

`apps/catalog/views/category_create.py`

```python
class CategoryCreateView(PermissionRequiredMixin, ModalFormMixin, CreateView):
    """Creation form."""

    permission_required = "catalog.add_category"
    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy("categories_index")
    modal_title = _("Create category")
    submit_label = _("Create")
    success_message = _("The category has been created.")
```

Il n'y a ni méthode `get` ni `post` : `CreateView` affiche le formulaire en GET ; en POST il valide,
enregistre et redirige, ou affiche les erreurs. Rediriger après un POST réussi évite qu'un
rechargement de la page envoie deux fois.

`apps/catalog/views/category_delete.py`

```python
class CategoryDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST."""

    permission_required = "catalog.delete_category"
    model = Category
    success_url = reverse_lazy("categories_index")
    modal_title = _("Delete category")
    success_message = _("The category has been deleted.")
    protected_message = _("This category still has products and cannot be deleted.")
```

Dans cette branche, le contrôle d'accès était « l'utilisateur est-il de l'équipe ? ». Le chapitre 7
le remplace par les permissions que vous voyez ici.

## Le template

Les templates héritent d'une mise en page et remplissent ses blocs :

`templates/base.html`

```django
    <main class="content">{% block content %}{% endblock %}</main>
  </div>
```

Un template enfant commence par `{% extends "base.html" %}` et définit `{% block content %}`. Tout
formulaire envoyé en POST contient `{% csrf_token %}` : Django rejette la requête sans lui, ce qui
empêche un autre site d'agir en votre nom. Les variables sont **échappées** automatiquement : une
catégorie nommée `<script>` s'affiche, elle ne s'exécute pas.

La liste elle-même parcourt les objets fournis par la vue :

`templates/catalog/category_list.html`

```django
          <tbody>
            {% for category in categories %}
              <tr>
                <td><a href="{{ category.get_absolute_url }}">{{ category.category_name|highlight:search }}</a></td>
                <td>{{ category.product_count }}</td>
                <td>{{ category.created_at|date:"M j, Y" }}</td>
                {% if perms.catalog.change_category or perms.catalog.delete_category %}
                  <td class="cell-actions">
                    <details class="kebab-wrap">
                      <summary class="kebab-btn" aria-label="{% translate 'Actions' %}">&#8942;</summary>
                      <div class="kebab-menu">
                        {% if perms.catalog.change_category %}<a class="kebab-action" href="{% url 'categories_edit' category.pk %}" data-modal>{% translate "Edit" %}</a>{% endif %}
                        {% if perms.catalog.delete_category %}<a class="kebab-action danger" href="{% url 'categories_delete' category.pk %}" data-modal>{% translate "Delete" %}</a>{% endif %}
                      </div>
                    </details>
                  </td>
                {% endif %}
              </tr>
            {% endfor %}
```

- `{{ ... }}` affiche une valeur, `{% ... %}` exécute une balise, `|` applique un filtre.
- `{% url 'categories_edit' category.pk %}` construit l'URL à partir de son nom.
- `perms.catalog.change_category` n'affiche l'action qu'à qui en a le droit (chapitre 7).
- `data-modal` demande au script d'ouvrir le lien dans la modale.

Le formulaire de la modale est commun à toutes les ressources :

`templates/partials/form_fragment.html`

```django
{% load i18n %}
<form method="post" action="{{ request.get_full_path }}"{% if form.is_multipart %} enctype="multipart/form-data"{% endif %} novalidate>
  {% csrf_token %}
  <div class="dialog-header">
    <h2 class="dialog-title">{{ modal_title }}</h2>
    <a class="dialog-close" href="{{ cancel_url }}" data-modal-close aria-label="{% translate 'Close' %}">&times;</a>
  </div>
  <div class="dialog-body">{% include "partials/form_fields.html" %}</div>
  <div class="dialog-footer">
    <a class="btn btn-outline" href="{{ cancel_url }}" data-modal-close>{% translate "Cancel" %}</a>
    <button class="btn btn-primary" type="submit" data-busy-label="{% translate 'Saving...' %}">{{ submit_label }}</button>
  </div>
</form>
```

## Un export CSV avec une vue fonction

`apps/catalog/views/export_categories.py`

```python
@require_GET
@permission_required("catalog.export_category", raise_exception=True)
def export_categories(request):
    """Stream every category as CSV."""
    writer = csv.writer(Echo())

    def rows():
        """Produce the header, then one line per category."""
        yield writer.writerow(["id", "category_name"])
        for category in Category.objects.iterator():
            yield writer.writerow([category.pk, _safe_cell(category.category_name)])

    return StreamingHttpResponse(
        rows(),
        content_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="categories.csv"'},
    )
```

`StreamingHttpResponse` envoie les lignes au fur et à mesure, sans construire le fichier en mémoire.
Une cellule commençant par `=` pourrait s'exécuter comme formule dans un tableur, d'où la
protection :

`apps/catalog/views/safe_cell.py`

```python
def _safe_cell(value):
    """Stop a spreadsheet from reading a value as a formula."""
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value
```

## Un filtre de template

`apps/catalog/templatetags/catalog_tags.py`

```python
@register.filter
def highlight(value, term):
    """Mark the searched term inside a value, escaping everything else."""
    text = str(value)
    if not term:
        return text
    parts = re.split(f"({re.escape(term)})", text, flags=re.IGNORECASE)
    # With one capturing group, the odd parts are the matches.
    return mark_safe(
        "".join(f"<mark>{escape(part)}</mark>" if i % 2 else escape(part) for i, part in enumerate(parts))
    )
```

`mark_safe` désactive l'échappement : chaque morceau est donc échappé d'abord. Ne l'utilisez qu'avec
cette précaution.

## Essayer

Créez, cherchez puis supprimez une catégorie. Désactivez JavaScript et recommencez : les mêmes URL
renvoient des pages complètes.

## Vérifiez vos acquis

1. Qu'est-ce qui exécute le SQL, `search()` ou la boucle du template ? *La boucle : les querysets
   sont paresseux.*
2. Pourquoi `{% csrf_token %}` ? *Pour prouver que le formulaire vient de votre site.*
