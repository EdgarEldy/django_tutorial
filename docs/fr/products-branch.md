# 4. Produits

Branche `feature/products`. Avant : [Catégories](categories-branch.md). Après :
[Clients](customers-branch.md).

**Objectif :** relier deux modèles, garder des données valides, interroger efficacement, chercher,
mettre en cache et gérer des fichiers.

## Relations et contraintes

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

- `ForeignKey` est une relation plusieurs-à-un. `related_name="products"` donne
  `category.products.all()`.
- `on_delete=PROTECT` refuse de supprimer une catégorie qui a encore des produits. `CASCADE` les
  supprimerait sans rien dire.
- `CheckConstraint` et `UniqueConstraint` sont imposées par PostgreSQL, quel que soit le code qui
  écrit.
- `DecimalField` sert à l'argent. N'utilisez jamais de nombres flottants pour des prix.
- `GeneratedField` est une colonne que PostgreSQL calcule lui-même, ici l'index de texte.

## Des requêtes regroupées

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

- Les objets `Q` combinent des conditions.
- `visible_to` centralise une règle : les visiteurs ne voient jamais les produits inactifs.
- `F("unit_price")` désigne la colonne : `raise_prices` est un seul `UPDATE` calculé par la base,
  sans conflit entre lecture et écriture.
- `Window` classe les lignes à l'intérieur de chaque catégorie sans les regrouper.

## La recherche en texte intégral

`icontains` cherche une suite de caractères. La recherche en texte intégral de PostgreSQL cherche des
**mots** et leurs variantes : le critère `q` interroge la colonne `search_document`, calculée par la
base à partir du nom et de la description, et indexée par un index GIN.

## Calculer dans la base

`annotate` ajoute à chaque objet une valeur calculée en SQL, et `Subquery` en va chercher une dans une
autre requête :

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

## Le problème N+1

Afficher la catégorie de 10 produits lancerait 1 requête pour la liste et 10 autres pour les
catégories. `select_related("category")` les réunit en une seule. Dans l'autre sens (une catégorie
et ses produits), utilisez `prefetch_related` :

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

Un test le garantit, en vérifiant que plus de lignes ne signifie pas plus de requêtes :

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

## Des filtres venus de l'URL

Un formulaire peut aussi valider un GET :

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

## Le cache

`apps/catalog/caching/active_statistics.py`

```python
def active_statistics():
    """Number and average price of the active products, from the cache."""
    return cache.get_or_set(
        STATISTICS_KEY, lambda: Product.objects.filter(active=True).statistics(), STATISTICS_TIMEOUT
    )
```

Un cache n'est juste que si on l'oublie quand les données changent :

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

## Les requêtes conditionnelles

Le navigateur renvoie l'`ETag` de la page qu'il possède ; si rien n'a changé, Django répond 304 sans
la reconstruire. L'étiquette doit inclure tout ce qui modifie la page : le visiteur, ses droits, la
langue.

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

## Les fichiers envoyés

`FileField` stocke le chemin en base et le fichier sous `MEDIA_ROOT`. Le fichier est validé sur son
**contenu**, pas seulement sur son nom :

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

Les fichiers sont servis par une vue qui vérifie qui a le droit de voir le produit :

`apps/catalog/views/product_datasheet.py`

```python
@login_not_required
@require_GET
def product_datasheet(request, pk):
    """Download the datasheet of a product the visitor may see."""
    return datasheet_response(_visible_product(request, pk))
```

## Flux et plan du site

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

## Essayer

Filtrez la liste, cherchez un mot, envoyez un PDF, puis renommez un `.txt` en `.pdf` et voyez-le
refusé.

## Vérifiez vos acquis

1. `select_related` ou `prefetch_related` pour `order.customer` ? *`select_related` : un seul objet.*
2. Pourquoi invalider le cache une seconde fois après le commit ? *Une lecture simultanée a pu
   mettre d'anciennes valeurs en cache.*
