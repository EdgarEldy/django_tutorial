# 3. Categories

Branch `feature/categories`. Previous: [Authentication](auth-branch.md). Next:
[Products](products-branch.md).

**Goal:** a first complete resource: list, search, create, edit, delete, export.

Follow this order for any resource: model, migration, form, view, URL, template, tests.

## The model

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

- A **field** becomes a column. `_("category name")` makes the label translatable.
- `ordering` sorts every query by default, which keeps pagination stable.
- `__str__` is what the admin and select boxes show.

Create and apply the migration:

```bash
python manage.py makemigrations catalog
python manage.py sqlmigrate catalog 0001   # see the SQL
python manage.py migrate
```

Migrations are committed: they are the history of the schema.

## A queryset of your own

`apps/catalog/managers/category_query_set.py`

```python
def search(self, term):
    """Categories whose name contains the term; all of them when it is empty."""
    term = term.replace("\x00", "").strip()
    return self.filter(category_name__icontains=term) if term else self
```

With `objects = CategoryQuerySet.as_manager()`, you write `Category.objects.search("dr")`, and the
query logic has one home.

## The form

`apps/catalog/forms/category_form.py`

```python
class CategoryForm(forms.ModelForm):
    """Create and edit a category."""

    class Meta:
        model = Category
        fields = ["category_name"]
        widgets = {"category_name": forms.TextInput(attrs={"placeholder": "e.g. Electronics"})}
```

A `ModelForm` derives its fields and validation from the model, including the unique constraint.
Only the listed fields can be written: never use `fields = "__all__"` on public input.

## The views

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

There is no `get` or `post` method: `CreateView` shows the form on GET; on POST it validates, saves
and redirects, or shows the errors. Redirecting after a successful POST means that reloading the
page does not submit twice.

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

In this branch the access check was "is the user staff?". Chapter 7 replaces it with the
permissions you see here.

## The template

Templates inherit from a layout and fill its blocks:

`templates/base.html`

```django
    <main class="content">{% block content %}{% endblock %}</main>
  </div>
```

A child template starts with `{% extends "base.html" %}` and defines `{% block content %}`.
Every form sent by POST contains `{% csrf_token %}`: Django rejects the request without it, which
stops another site from acting in your name. Variables are **escaped** automatically, so a category
named `<script>` is displayed, not executed.

The list itself loops over the objects given by the view:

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

- `{{ ... }}` prints a value, `{% ... %}` runs a tag, `|` applies a filter.
- `{% url 'categories_edit' category.pk %}` builds the URL from its name.
- `perms.catalog.change_category` shows the action only to those allowed (chapter 7).
- `data-modal` asks the script to open the link in the modal.

The form of the modal is shared by every resource:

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

## A CSV export with a function view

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

`StreamingHttpResponse` sends rows as they are produced, without building the file in memory. A cell
starting with `=` could run as a formula in a spreadsheet, hence the protection:

`apps/catalog/views/safe_cell.py`

```python
def _safe_cell(value):
    """Stop a spreadsheet from reading a value as a formula."""
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value
```

## A template filter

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

`mark_safe` disables escaping, so each part is escaped first. Use it only this carefully.

## Try it

Create, search, then delete a category. Disable JavaScript and do it again: the same URLs return
full pages.

## Check your understanding

1. What runs the SQL, `search()` or the loop in the template? *The loop: querysets are lazy.*
2. Why `{% csrf_token %}`? *To prove the form comes from your own site.*
