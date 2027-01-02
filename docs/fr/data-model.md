# Modèle de données

## Vue d'ensemble

```mermaid
erDiagram
    categories ||--o{ products : contient
    products ||--o{ order_items : "est commandé dans"
    orders ||--|{ order_items : comporte
    customers ||--o{ orders : passe
    users |o--o{ orders : saisit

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

Lecture des traits : une catégorie contient zéro ou plusieurs produits ; une commande comporte au
moins une ligne ; une commande peut ne plus avoir d'auteur.

## Les choix qui structurent le modèle

**La ligne de commande recopie le prix.** `OrderItem.unit_price` fige le prix du jour. Lire le prix
du produit ferait changer le montant d'anciennes commandes.

**Le total est enregistré.** Il pourrait se recalculer, mais l'enregistrer permet de trier, filtrer
et additionner en SQL. Seul le service l'écrit.

**On désactive au lieu de supprimer.** Un produit déjà commandé ne peut pas disparaître sans fausser
l'historique : `active=False` le retire de la vente.

## Que se passe-t-il à la suppression

`on_delete` dit ce que devient la ligne qui pointe vers un objet supprimé.

| Relation | Règle | Conséquence |
|---|---|---|
| produit → catégorie | `PROTECT` | Catégorie avec produits : suppression refusée |
| commande → client | `PROTECT` | Client avec commandes : suppression refusée |
| ligne → produit | `PROTECT` | Produit commandé : suppression refusée |
| ligne → commande | `CASCADE` | Les lignes partent avec leur commande |
| commande → auteur | `SET_NULL` | La commande reste, sans auteur |

## Les règles imposées par la base

Un formulaire peut être contourné ; une contrainte de base, non.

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

| Règle | Où |
|---|---|
| Nom de catégorie unique, sans tenir compte de la casse | `categories` |
| Nom de produit unique dans sa catégorie | `products` |
| Prix strictement positif | `products` |
| E-mail unique, sans tenir compte de la casse | `customers`, `users` |
| Nom d'utilisateur unique, sans tenir compte de la casse | `users` |
| Quantité d'au moins 1, produit une seule fois par commande | `order_items` |

## Les tables communes et techniques

`TimeStampedModel` donne `created_at` et `updated_at` aux modèles métier :

`apps/core/models/time_stamped_model.py`

```python
class TimeStampedModel(models.Model):
    """Abstract base adding audit columns to any model."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

`core.HistoryEntry` garde qui a fait quoi sur un objet de n'importe quel modèle :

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

Les utilisateurs sont `accounts.User`. Les rôles sont les **groupes** de Django, les droits ses
**permissions** : aucune table propre au projet.

## Les migrations

Chaque changement de schéma est un fichier versionné, appliqué dans l'ordre des dépendances.

```bash
python manage.py showmigrations            # ce qui est appliqué
python manage.py sqlmigrate orders 0001    # le SQL d'une migration
```

Certaines ne changent pas le schéma mais ajoutent des lignes : les rôles
(`accounts.0003_default_roles`) et la page d'aide (`core.0002_help_pages`).

## Interroger le modèle

Dans `python manage.py shell` :

```python
from apps.orders.models import Order

order = Order.objects.select_related("customer").first()
order.customer                      # un seul objet
order.items.all()                   # ses lignes (related_name="items")
order.history.all()                 # son historique
Order.objects.filter(status=Order.Status.CONFIRMED, customer__last_name__istartswith="h")
```

La double barre basse `__` traverse une relation (`customer__last_name`) ou choisit un opérateur
(`__istartswith`).
