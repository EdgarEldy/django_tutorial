# Architecture

Cette page explique comment le code est découpé et pourquoi. Lisez d'abord
[Django de zéro](django-basics.md) si les mots *vue*, *modèle* ou *template* ne vous disent rien.

## Pourquoi un découpage

Django n'impose aucune organisation : on peut tout écrire dans `models.py` et `views.py`. Cela marche
pour un petit site, puis les fichiers grossissent, les règles se dupliquent et plus personne ne sait
où chercher. Le projet suit deux conventions répandues :

- celle de **cookiecutter-django** : la configuration à part des applications, des dépendances et des
  réglages par environnement ;
- celle du **Django Styleguide de HackSoft** : les écritures dans des *services*, les lectures
  complexes dans des *sélecteurs*.

## L'arborescence

```
django_tutorial/
    manage.py            point d'entrée des commandes
    config/              le projet, sans logique métier
        settings/        base.py, local.py, test.py, production.py
        urls.py          toutes les URL
        env.py           lecture de .env
        wsgi.py asgi.py  ce que le serveur web charge
    apps/
        core/            modèles abstraits, historique, middleware, journal, santé, aide
        accounts/        utilisateurs, authentification, rôles, jetons
        catalog/         catégories et produits
        customers/       clients
        orders/          commandes, tableau de bord, synthèse des ventes
    templates/           base.html, partials/, un dossier par application
    static/              css/ et js/
    locale/              traductions
    media/               fichiers envoyés (hors Git)
    requirements/        base.txt, local.txt, production.txt
    docker/              Dockerfile
```

`core` ne dépend d'aucune autre application ; `accounts` et `catalog` s'appuient sur elle ; `orders`
s'appuie sur `catalog` et `customers`. Une dépendance va dans l'autre sens : la page d'un client, dans
`customers`, lit les commandes pour afficher son total.

## Les couches et leur rôle

| Couche | Répond à | N'y mettez pas |
|---|---|---|
| Modèle | Que stocke-t-on, et qu'est-ce qui est toujours vrai ? | La logique d'un écran |
| Manager / QuerySet | Quelles requêtes réutilise-t-on ? | Des écritures avec règles |
| Sélecteur | Comment lire des données composées ? | Des écritures |
| Service | Comment modifier les données sans casser les règles ? | La production de pages HTML |
| Formulaire | La saisie est-elle valide ? | Les règles qui valent aussi hors du formulaire |
| Vue | Qui a le droit, quoi appeler, quoi afficher ? | Les règles métier |
| Template | À quoi ressemble la page ? | Des décisions de sécurité |
| Signal | Que faire en réaction à un évènement ? | L'action principale |

Toute ressource n'a pas toutes les couches. Les catégories n'ont pas de service : un `ModelForm`
suffit, car enregistrer une catégorie n'a aucune règle particulière. Les commandes en ont, car une
écriture touche plusieurs tables et doit respecter des règles.

## Suivre une écriture à travers les couches

Création d'une commande, `POST /orders/add/` :

```mermaid
sequenceDiagram
    participant N as Navigateur
    participant V as OrderCreateView
    participant F as OrderForm et formset
    participant S as save_order
    participant B as PostgreSQL
    N->>V: POST client et lignes
    V->>V: droits add_order et view_customer
    V->>F: valider
    F-->>V: données propres
    V->>S: save_order(customer, lines, author)
    S->>B: BEGIN, verrou sur les produits
    S->>B: INSERT commande et lignes, calcul du total
    S->>B: COMMIT
    V-->>N: redirection vers la commande
```

La vue ne calcule rien : elle convertit le formulaire en arguments et traduit une
`ValidationError` du service en message sur le formulaire.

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

## Un module par définition

Quand un module contiendrait plusieurs classes, il devient un paquet. `__init__.py` les réexporte,
pour que les imports restent courts :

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

On écrit donc toujours `from apps.orders.models import Order`, quel que soit le fichier qui contient
la classe. `views/` et `models/` sont toujours des paquets ; `urls.py`, `apps.py` et les migrations
restent là où Django les attend.

## La chaîne des middlewares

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

Une requête traverse la liste de haut en bas, la réponse de bas en haut. L'ordre a des raisons :

| Middleware | Pourquoi à cette place |
|---|---|
| `SecurityMiddleware` | Redirige vers HTTPS avant tout travail |
| `RequestLoggingMiddleware` | Haut placé, il chronomètre le reste |
| `SessionMiddleware` | La langue et l'utilisateur ont besoin de la session |
| `LocaleMiddleware`, `TimezoneMiddleware` | Fixent la langue et le fuseau avant la vue |
| `CsrfViewMiddleware` | Refuse un POST sans jeton avant d'exécuter la vue |
| `AuthenticationMiddleware`, puis `LoginRequiredMiddleware` | Identifier, ensuite exiger la connexion |
| `RedirectFallbackMiddleware` | Agit en dernier, seulement sur une 404 |

## Les modales sans application monopage

Django produit et valide les formulaires ; le JavaScript ne fait que les transporter.

```mermaid
sequenceDiagram
    participant N as Navigateur
    participant D as Vue Django
    N->>D: GET /categories/add/ avec X-Modal
    D-->>N: fragment HTML du formulaire
    N->>D: POST avec le jeton CSRF
    alt saisie refusée
        D-->>N: le formulaire avec ses erreurs
    else saisie acceptée
        D-->>N: 204 et X-Redirect
        N->>D: GET la liste
    end
```

Sans JavaScript, le lien ouvre la même URL en page complète : c'est l'**amélioration progressive**.
Le comportement côté serveur est dans `ModalMixin`, expliqué dans
[Les fondations](core-architecture-branch.md#des-vues-réutilisables-pour-les-modales).

## Sécurité, cache et fichiers

| Sujet | Choix du projet |
|---|---|
| Accès | Connexion exigée partout, sauf vues marquées `login_not_required` ; permissions par vue |
| CSRF, XSS, injection SQL | Jeton Django, échappement des templates, ORM et paramètres |
| Fichiers envoyés | Validés sur leur contenu, servis par une vue qui vérifie les droits |
| Journal | Méthode, chemin, statut, durée ; ni corps, ni en-têtes, ni jetons ; JSON en production |
| Dates | Stockées en UTC, affichées dans le fuseau du navigateur |

Ce qui est mis en cache, et ce qui l'invalide :

| Valeur | Invalidation |
|---|---|
| Statistiques et descriptions des produits | Signaux à l'enregistrement et à la suppression d'un produit |
| Chiffres du tableau de bord | Signaux des commandes, clients, produits et catégories |
| Flux et plan du site | Expiration après cinq minutes |
