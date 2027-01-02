# 6. Commandes

Branche `feature/orders`. Avant : [Clients](customers-branch.md). Après :
[Rôles et permissions](roles-permissions-branch.md).

**Objectif :** le cœur du métier : une commande avec ses lignes, des règles, des accès simultanés et
des effets de bord.

## En-tête et lignes

`apps/orders/models/order.py`

```python
class Order(TimeStampedModel):
    """A purchase of one customer. Written through `apps.orders.services`."""

    class Status(models.TextChoices):
        """Life of an order."""

        PENDING = "PENDING", _("Pending")
        CONFIRMED = "CONFIRMED", _("Confirmed")
        CANCELLED = "CANCELLED", _("Cancelled")

    # Any transition that is not listed is refused.
    TRANSITIONS = {
        Status.PENDING: {Status.CONFIRMED, Status.CANCELLED},
        Status.CONFIRMED: {Status.CANCELLED},
        Status.CANCELLED: set(),
    }

    customer = models.ForeignKey(Customer, verbose_name=_("customer"), on_delete=models.PROTECT, related_name="orders")
    order_number = models.UUIDField(_("order number"), default=uuid.uuid4, unique=True, editable=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="orders"
    )
    status = models.CharField(_("status"), max_length=10, choices=Status, default=Status.PENDING)
    total_amount = models.DecimalField(_("total"), max_digits=12, decimal_places=2, default=0)
    history = GenericRelation(HistoryEntry)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = _("order")
        verbose_name_plural = _("orders")
        permissions = [("confirm_order", "Can confirm orders"), ("cancel_order", "Can cancel orders")]
        indexes = [models.Index(fields=["status", "created_at"], name="orders_order_status_idx")]

    def __str__(self):
        """Short form of the order number."""
        return f"#{str(self.order_number)[:8]}"

    def get_absolute_url(self):
        """Page of the order."""
        return reverse("orders_detail", args=[self.pk])

    @property
    def is_pending(self):
        """Only a pending order can be changed or deleted."""
        return self.status == self.Status.PENDING

    @property
    def total_quantity(self):
        """Number of articles of all the lines."""
        return sum(item.quantity for item in self.items.all())

    def can_become(self, status):
        """Tell whether the transition is allowed."""
        return status in self.TRANSITIONS[self.Status(self.status)]

    @property
    def can_be_cancelled(self):
        """Used by the templates."""
        return self.can_become(self.Status.CANCELLED)
```

`apps/orders/models/order_item.py`

```python
class OrderItem(TimeStampedModel):
    """One product of an order, with the price it had when it was ordered."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, verbose_name=_("product"), on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(_("quantity"))
    unit_price = models.DecimalField(_("unit price"), max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["pk"]
        verbose_name = _("order line")
        verbose_name_plural = _("order lines")
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="orders_item_quantity_positive"),
            models.UniqueConstraint(
                fields=["order", "product"],
                name="orders_item_product_once",
                violation_error_message=_("Each product appears once in an order."),
            ),
        ]

    def __str__(self):
        """Quantity and product."""
        return f"{self.quantity} x {self.product}"

    @property
    def subtotal(self):
        """Price of the line."""
        return self.quantity * self.unit_price
```

La ligne **copie** le prix. Sinon, changer le prix d'un produit réécrirait les commandes passées. Les
changements de statut autorisés sont des données (`TRANSITIONS`), vérifiées à un seul endroit.

## Pourquoi un service

Une commande est écrite par le formulaire web, l'administration et les tests. Si les règles vivaient
dans une vue, les autres chemins les ignoreraient. Un **service** est une simple fonction qui porte
l'écriture et ses règles.

`apps/orders/services/save_order.py`

```python
@transaction.atomic
def save_order(*, customer, lines, author=None, order=None):
    """Create an order, or replace the lines of a pending one.

    `lines` is a list of (product, quantity). Prices come from the database,
    never from the caller; a line that was already there keeps its price.
    """
    products = _locked_products(lines)
    editing = order is not None
    former_prices = {}
    if editing:
        order = _lock(order.pk)
        _require_pending(order)
        former_prices = dict(order.items.values_list("product_id", "unit_price"))
        order.items.all().delete()
        order.customer = customer
    else:
        order = Order.objects.create(customer=customer, created_by=author)
    items = [
        OrderItem(
            order=order,
            product=products[product.pk],
            quantity=quantity,
            unit_price=former_prices.get(product.pk, products[product.pk].unit_price),
        )
        for product, quantity in lines
    ]
    total = sum(item.subtotal for item in items)
    if total > MAX_TOTAL:
        raise ValidationError(_("The total of the order is too large."), code="total_too_large")
    OrderItem.objects.bulk_create(items)
    order.total_amount = total
    order.save()
    if editing:
        record(order, HistoryEntry.Action.UPDATED, author)
    return order
```

Lisez-la attentivement :

- `@transaction.atomic` : tout réussit, ou rien n'est écrit.
- Les prix et le total viennent de la base, jamais de la requête.
- Les arguments après `*` doivent être nommés, ce qui rend les appels lisibles.

## Les accès simultanés

Deux personnes qui confirment et suppriment la même commande au même instant ne doivent pas réussir
toutes les deux. `select_for_update` verrouille les lignes jusqu'à la fin de la transaction.

`apps/orders/services/locked_products.py`

```python
def _locked_products(lines):
    """Check the lines and lock their products, in a stable order to avoid deadlocks."""
    if not lines:
        raise ValidationError(_("An order needs at least one line."), code="empty_order")
    if any(not 1 <= quantity <= MAX_QUANTITY for _product, quantity in lines):
        raise ValidationError(_("A quantity must be between 1 and 10000."), code="bad_quantity")
    ids = [product.pk for product, _quantity in lines]
    if len(set(ids)) != len(ids):
        raise ValidationError(_("Each product appears once in an order."), code="duplicate_product")
    products = Product.objects.select_for_update().filter(pk__in=ids).order_by("pk")
    found = {product.pk: product for product in products}
    if len(found) != len(ids):
        raise ValidationError(_("A product of the order no longer exists."), code="missing_product")
    _refuse_inactive(found.values())
    return found
```

Verrouiller les produits dans un ordre fixe (`order_by("pk")`) évite les interblocages.

`apps/orders/services/confirm_order.py`

```python
@transaction.atomic
def confirm_order(order_id, author=None):
    """Confirm a pending order; receivers of `order_confirmed` are told."""
    # Lock the order, then its products, before checking: neither can change meanwhile.
    _lock(order_id)
    ids = OrderItem.objects.filter(order_id=order_id).values("product_id")
    _refuse_inactive(Product.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
    order = _transition(order_id, Order.Status.CONFIRMED, HistoryEntry.Action.CONFIRMED, author)
    order_confirmed.send(sender=Order, order=order)
    return order
```

`confirm_many` imbrique des blocs `atomic`, qui sont des **points de sauvegarde** : une commande
refusée n'annule pas les autres.

`apps/orders/services/confirm_many.py`

```python
def confirm_many(orders, author=None):
    """Confirm several orders; each one has its own savepoint.

    A refused order does not undo the others.
    """
    confirmed = refused = 0
    with transaction.atomic():
        for order in orders:
            try:
                with transaction.atomic():
                    confirm_order(order.pk, author)
                confirmed += 1
            except ValidationError:
                refused += 1
    return confirmed, refused
```

## Un formulaire à lignes : les formsets

`apps/orders/forms/order_item_form_set.py`

```python
OrderItemFormSet = forms.inlineformset_factory(
    Order, OrderItem, form=OrderItemForm, extra=0, min_num=1, validate_min=True, max_num=50, validate_max=True
)
```

Un formset répète un formulaire. Des champs cachés, le **formulaire de gestion**, indiquent à Django
combien de lignes ont été envoyées (`items-TOTAL_FORMS`). La vue valide l'en-tête et les lignes, puis
appelle le service :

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

## Signaux et effets de bord

`apps/orders/signals/email_confirmation.py`

```python
@receiver(order_confirmed)
def email_confirmation(sender, order, **kwargs):
    """Send the message only once the confirmation is committed.

    `robust` keeps a mail failure from turning a saved confirmation into an error.
    """
    pk = order.pk
    transaction.on_commit(lambda: send_confirmation(pk), robust=True)
```

Un e-mail ne se reprend pas. `on_commit` attend que les données soient réellement enregistrées, et
`robust=True` empêche une panne de messagerie de casser la requête.

## Un historique avec une relation générique

`HistoryEntry` peut désigner n'importe quel modèle, par son type de contenu et son identifiant :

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

## Modèle proxy et administration

`apps/orders/models/pending_order.py`

```python
class PendingOrder(Order):
    """Proxy of `Order`: same table, its own list in the admin."""

    objects = PendingOrderManager()

    class Meta:
        proxy = True
        verbose_name = _("pending order")
        verbose_name_plural = _("pending orders")
```

La même table, vue autrement. L'administration protège aussi les règles :

`apps/orders/admin/order_admin.py`

```python
def get_actions(self, request):
    """The bulk deletion would ignore the pending rule."""
    actions = super().get_actions(request)
    actions.pop("delete_selected", None)
    return actions
```

## Une vue asynchrone

`apps/orders/views/summary.py`

```python
@require_GET
@permission_required("orders.view_order", raise_exception=True)
async def summary(request):
    """Sales per status, in an asynchronous view."""
    context = await selectors.sales_summary()
    # Template context processors are synchronous.
    return await sync_to_async(render)(request, "orders/summary.html", context)
```

`apps/orders/selectors/sales_summary.py`

```python
async def sales_summary():
    """Orders and amounts per status, read with the asynchronous ORM."""
    rows = Order.objects.values("status").annotate(orders=Count("pk"), amount=Sum("total_amount")).order_by("status")
    by_status = [{**row, "label": Order.Status(row["status"]).label} async for row in rows]
    totals = await Order.objects.filter(status=Order.Status.CONFIRMED).aaggregate(revenue=Sum("total_amount"))
    return {"by_status": by_status, "revenue": totals["revenue"] or Decimal("0")}
```

L'asynchrone aide quand une vue attend des entrées-sorties lentes ; il n'accélère pas une requête.
Les templates restent synchrones, d'où `sync_to_async`.

## Vérifiez vos acquis

1. Que se passe-t-il si le total est trop grand, après la suppression des anciennes lignes ? *La
   transaction est annulée : les lignes sont toujours là.*
2. Pourquoi envoyer l'e-mail de confirmation avec `on_commit` ? *Pour qu'aucun e-mail n'annonce un
   changement qui a été annulé.*
