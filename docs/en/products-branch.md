# 4. Products

Branch `feature/products`. Previous: [Categories](categories-branch.md). Next:
[Customers](customers-branch.md).

**Goal:** relate two models, keep data valid, query efficiently, search, cache and handle files.

## Relations and constraints

`apps/catalog/models/product.py`

```python
class Product(TimeStampedModel):
    """An article of one category, withdrawn with `active` rather than deleted."""

    category = models.ForeignKey(
        Category, verbose_name=_("category"), on_delete=models.PROTECT, related_name="products"
    )
    product_name = models.CharField(_("product name"), max_length=255)
    unit_price = models.DecimalField(_("unit price"), max_digits=12, decimal_places=2)
    description = models.CharField(_("description"), max_length=500, blank=True)
    active = models.BooleanField(_("active"), default=True)
    datasheet = models.FileField(
        _("datasheet"),
        upload_to="datasheets/",
        blank=True,
        validators=[validate_pdf_extension, validate_datasheet],
        help_text=_("PDF, 2 MB at most."),
    )
    # Computed and stored by PostgreSQL, then indexed for the full-text search.
    search_document = models.GeneratedField(
        expression=SearchVector("product_name", "description", config="english"),
        output_field=SearchVectorField(),
        db_persist=True,
    )

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["product_name"]
        verbose_name = _("product")
        verbose_name_plural = _("products")
        indexes = [
            models.Index(fields=["unit_price"], name="catalog_product_price_idx"),
            GinIndex(fields=["search_document"], name="catalog_product_search_idx"),
        ]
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

    def __str__(self):
        """The name identifies a product for people."""
        return self.product_name

    def get_absolute_url(self):
        """Public page of the product."""
        return reverse("products_detail", args=[self.pk])
```

- `ForeignKey` is a many-to-one relation. `related_name="products"` gives `category.products.all()`.
- `on_delete=PROTECT` refuses to delete a category that still has products. `CASCADE` would delete
  them silently.
- `CheckConstraint` and `UniqueConstraint` are enforced by PostgreSQL, whatever code writes.
- `DecimalField` is for money. Never use floating point for prices.
- `GeneratedField` is a column PostgreSQL computes itself, here the text index.

## Queries that belong together

`apps/catalog/managers/product_query_set.py`

```python
class ProductQuerySet(models.QuerySet):
    """Queries on products."""

    ORDERINGS = {
        "name": ("product_name", "pk"),
        "-name": ("-product_name", "-pk"),
        "price": ("unit_price", "pk"),
        "-price": ("-unit_price", "-pk"),
    }

    def visible_to(self, user):
        """Everyone sees active products; those who may change them see them all."""
        return self if user.has_perm("catalog.change_product") else self.filter(active=True)

    def filtered(self, category=None, name="", q="", min_price=None, max_price=None, ordering=""):
        """Apply the criteria that are given, then the requested order."""
        criteria = models.Q()
        if category is not None:
            criteria &= models.Q(category=category)
        if name:
            criteria &= models.Q(product_name__icontains=name)
        if q:
            criteria &= models.Q(search_document=SearchQuery(q, config="english", search_type="websearch"))
        if min_price is not None:
            criteria &= models.Q(unit_price__gte=min_price)
        if max_price is not None:
            criteria &= models.Q(unit_price__lte=max_price)
        return self.filter(criteria).order_by(*self.ORDERINGS.get(ordering, self.ORDERINGS["name"]))

    def with_price_rank(self):
        """Rank each product by price inside its category, with a window function."""
        return self.annotate(
            price_rank=models.Window(
                expression=Rank(),
                partition_by=[models.F("category")],
                order_by=models.F("unit_price").desc(),
            )
        )

    def statistics(self):
        """Number and average price of the products of the queryset."""
        return self.aggregate(total=models.Count("pk"), average=Round(models.Avg("unit_price"), 2))

    def raise_prices(self, percent):
        """Change every price in one UPDATE, computed by the database."""
        factor = 1 + Decimal(percent) / 100
        # `update` skips `auto_now`: set the date the conditional requests rely on.
        return self.update(unit_price=Round(models.F("unit_price") * factor, 2), updated_at=Now())
```

- `Q` objects combine conditions.
- `visible_to` centralises a rule: visitors never see inactive products.
- `F("unit_price")` refers to the column, so `raise_prices` is one `UPDATE` computed by the
  database, with no race between reading and writing.
- `Window` ranks rows inside each category without collapsing them.

## Full-text search

`icontains` looks for a sequence of characters. PostgreSQL full-text search looks for **words** and
their variants: the `q` criterion queries the `search_document` column, computed by the database from
name and description, and indexed with a GIN index.

## Computing in the database

`annotate` adds to each object a value computed in SQL, and `Subquery` fetches one from another query:

`apps/catalog/managers/category_query_set.py`

```python
def with_product_count(self, only_active=False):
    """Add to each category the number and total price of its products.

    Visitors get `only_active`: figures must not reveal a withdrawn product.
    """
    counted = models.Q(products__active=True) if only_active else None
    money = models.DecimalField(max_digits=14, decimal_places=2)
    total = models.Sum("products__unit_price", filter=counted)
    return self.annotate(
        product_count=models.Count("products", filter=counted),
        product_value=Coalesce(total, Decimal("0"), output_field=money),
    )
```

`apps/catalog/managers/category_query_set.py`

```python
def with_top_product(self):
    """Add the name of the most expensive active product of each category."""
    from apps.catalog.models import Product

    best = Product.objects.filter(category=models.OuterRef("pk"), active=True).order_by("-unit_price", "pk")
    return self.annotate(top_product=models.Subquery(best.values("product_name")[:1]))
```

## The N+1 problem

Showing the category of 10 products would run 1 query for the list and 10 more for the categories.
`select_related("category")` joins them into one. For the reverse direction (a category and its
products) use `prefetch_related`:

`apps/catalog/views/category_detail.py`

```python
@method_decorator(login_not_required, name="dispatch")
class CategoryDetailView(DetailView):
    """A category, its figures and its products ranked by price."""

    context_object_name = "category"

    def get_queryset(self):
        """Fetch the products in one extra query."""
        products = Product.objects.visible_to(self.request.user).with_price_rank().order_by("price_rank", "pk")
        return (
            Category.objects.with_product_count(only_active=not self.request.user.has_perm("catalog.change_product"))
            .with_top_product()
            .prefetch_related(Prefetch("products", queryset=products, to_attr="ranked_products"))
        )
```

A test protects this, by checking that more rows do not mean more queries:

`apps/catalog/tests/test_product_list.py`

```python
def test_03_should_use_a_constant_number_of_queries_when_rows_grow(self):
    """`select_related` avoids one query per row."""
    with CaptureQueriesContext(connection) as small:
        self.client.get(self.index)
    for number in range(5):
        category = Category.objects.create(category_name=f"C{number}")
        Product.objects.create(category=category, product_name="Item", unit_price=1)
    cache.clear()

    with self.assertNumQueries(len(small.captured_queries)):
        self.client.get(self.index)
```

## Filters from the query string

A form can also validate a GET:

`apps/catalog/forms/product_filter_form.py`

```python
def clean(self):
    """The price range must not be inverted."""
    data = super().clean()
    low, high = data.get("min_price"), data.get("max_price")
    if low is not None and high is not None and low > high:
        self.add_error("max_price", _("The maximum is lower than the minimum."))
    return data
```

## Cache

`apps/catalog/caching/active_statistics.py`

```python
def active_statistics():
    """Number and average price of the active products, from the cache."""
    return cache.get_or_set(
        STATISTICS_KEY, lambda: Product.objects.filter(active=True).statistics(), STATISTICS_TIMEOUT
    )
```

A cache is only right if it is forgotten when data changes:

`apps/catalog/signals/forget_cached_product.py`

```python
@receiver([post_save, post_delete], sender=Product)
def forget_cached_product(sender, instance, **kwargs):
    """A change makes the cached values stale."""
    pk = instance.pk
    caching.invalidate([pk])
    # Again after the commit: a concurrent read may have cached the old values.
    transaction.on_commit(lambda: caching.invalidate([pk]))
```

## Conditional requests

The browser sends back the `ETag` of the page it has; if nothing changed, Django answers 304 without
rendering. The tag must include everything that changes the page: the visitor, their rights, the
language.

`apps/catalog/views/product_etag.py`

```python
def _product_etag(request, pk):
    """The page also depends on the visitor; a pending message forbids a 304."""
    if len(get_messages(request)):
        return None
    parts = [
        str(pk),
        _product_modified(request, pk).isoformat(),
        str(request.user.pk),
        str(request.user.has_perm("catalog.change_product")),
        get_language(),
        request.COOKIES.get("csrftoken", ""),
    ]
    return '"' + hashlib.sha256("|".join(parts).encode()).hexdigest() + '"'
```

## Uploaded files

`FileField` stores the path in the database and the file under `MEDIA_ROOT`. The file is validated
by its **content**, not only its name:

`apps/catalog/validators.py`

```python
def validate_datasheet(file):
    """Refuse a file that is too large or does not start like a PDF."""
    if getattr(file, "_committed", False):
        # Already stored and checked; it may even be missing from the disk.
        return
    if file.size > MAX_DATASHEET_SIZE:
        raise ValidationError(_("The file must not exceed 2 MB."), code="file_too_large")
    position = file.tell()
    file.seek(0)
    header = file.read(5)
    file.seek(position)
    if header != b"%PDF-":
        raise ValidationError(_("The file is not a PDF document."), code="not_a_pdf")
```

Files are served by a view that checks who may see the product:

`apps/catalog/views/product_datasheet.py`

```python
@login_not_required
@require_GET
def product_datasheet(request, pk):
    """Download the datasheet of a product the visitor may see."""
    return datasheet_response(_visible_product(request, pk))
```

## Feed and sitemap

`apps/catalog/sitemaps.py`

```python
class ProductSitemap(Sitemap):
    """One entry per active product."""

    changefreq = "weekly"

    def items(self):
        """Active products only."""
        return Product.objects.filter(active=True).order_by("pk")

    def lastmod(self, product):
        """Date of the last change."""
        return product.updated_at
```

## Try it

Filter the list, search a word, upload a PDF, then rename a `.txt` to `.pdf` and watch it refused.

## Check your understanding

1. `select_related` or `prefetch_related` for `order.customer`? *`select_related`: one object.*
2. Why invalidate the cache again after the commit? *A concurrent read may have cached old values.*
