# Data model

## Overview

```mermaid
erDiagram
    categories ||--o{ products : contains
    products ||--o{ order_items : "is ordered in"
    orders ||--|{ order_items : has
    customers ||--o{ orders : places
    users |o--o{ orders : creates

    categories {
        string category_name UK
    }
    products {
        bigint category_id FK
        string product_name
        decimal unit_price
        string description
        boolean active
        file datasheet
    }
    customers {
        string first_name
        string last_name
        string telephone
        string email UK
        string address
    }
    orders {
        bigint customer_id FK
        bigint created_by_id FK
        uuid order_number UK
        string status
        decimal total_amount
    }
    order_items {
        bigint order_id FK
        bigint product_id FK
        int quantity
        decimal unit_price
    }
```

Reading the lines: a category holds zero or more products; an order has at least one line; an order
may have lost its author.

## The choices that shape it

**The order line copies the price.** `OrderItem.unit_price` freezes the price of the day. Reading the
product price would change old orders.

**The total is stored.** It could be recomputed, but storing it allows sorting, filtering and summing
in SQL. Only the service writes it.

**Deactivate rather than delete.** An ordered product cannot vanish without falsifying history:
`active=False` withdraws it from sale.

## What deletion does

`on_delete` says what happens to the row pointing at a deleted object.

| Relation | Rule | Effect |
|---|---|---|
| product → category | `PROTECT` | A category with products cannot be deleted |
| order → customer | `PROTECT` | A customer with orders cannot be deleted |
| line → product | `PROTECT` | An ordered product cannot be deleted |
| line → order | `CASCADE` | Lines leave with their order |
| order → author | `SET_NULL` | The order stays, without author |

## Rules enforced by the database

A form can be bypassed; a database constraint cannot.

`apps/catalog/models/product.py`

```python
        constraints = [
            models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="catalog_product_price_positive",
                violation_error_message=_("The unit price must be greater than 0."),
            ),
            models.UniqueConstraint(
                Lower("product_name"),
                "category",
                name="catalog_product_name_ci",
                violation_error_message=_("This category already has a product with that name."),
            ),
        ]
```

| Rule | Where |
|---|---|
| Category name unique whatever the case | `categories` |
| Product name unique in its category | `products` |
| Price strictly positive | `products` |
| Email unique whatever the case | `customers`, `users` |
| Username unique whatever the case | `users` |
| Quantity at least 1, a product once per order | `order_items` |

## Shared and technical tables

`TimeStampedModel` gives `created_at` and `updated_at` to the business models:

`apps/core/models/time_stamped_model.py`

```python
class TimeStampedModel(models.Model):
    """Abstract base adding audit columns to any model."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

`core.HistoryEntry` records who did what on an object of any model:

`apps/core/models/history_entry.py`

```python
class HistoryEntry(TimeStampedModel):
    """One change made to one object."""

    class Action(models.TextChoices):
        """What happened."""

        CREATED = "created", _("Created")
        UPDATED = "updated", _("Updated")
        CONFIRMED = "confirmed", _("Confirmed")
        CANCELLED = "cancelled", _("Cancelled")

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")
    action = models.CharField(max_length=20, choices=Action)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["created_at", "pk"]
        indexes = [models.Index(fields=["content_type", "object_id"], name="core_history_object_idx")]

    def __str__(self):
        """Action and date."""
        return f"{self.get_action_display()} {self.created_at:%Y-%m-%d %H:%M}"
```

Users are `accounts.User`. Roles are Django **groups** and rights Django **permissions**: no table of
the project's own.

## Migrations

Each schema change is a versioned file, applied in dependency order.

```bash
python manage.py showmigrations            # what is applied
python manage.py sqlmigrate orders 0001    # the SQL of one migration
```

Some change no schema but add rows: the roles (`accounts.0003_default_roles`) and the help page
(`core.0002_help_pages`).

## Querying the model

In `python manage.py shell`:

```python
from apps.orders.models import Order

order = Order.objects.select_related("customer").first()
order.customer                      # one object
order.items.all()                   # its lines (related_name="items")
order.history.all()                 # its history
Order.objects.filter(status=Order.Status.CONFIRMED, customer__last_name__istartswith="h")
```

The double underscore `__` crosses a relation (`customer__last_name`) or picks an operator
(`__istartswith`).
