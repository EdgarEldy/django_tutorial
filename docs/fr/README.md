# Documentation de Django Tutorial

[English](../en/README.md) | Français

Cette documentation enseigne Django 5.2 en expliquant une application complète de gestion de
magasin : catégories, produits, clients, commandes, utilisateurs et rôles, avec des pages rendues
par le serveur.

## À qui elle s'adresse

Vous connaissez les bases de Python (fonctions, classes, décorateurs) et les notions du web (URL,
HTTP, HTML). Aucune expérience de Django n'est nécessaire.

## Comment la lire

1. Lancez le projet avec [Installation](installation.md).
2. Lisez [Django de zéro](django-basics.md) : le vocabulaire et le trajet d'une requête.
3. Suivez les chapitres dans l'ordre. Chacun correspond à une branche Git et ajoute une tranche de
   l'application.

| Chapitre | Branche | Vous apprenez |
|---|---|---|
| [1. Les fondations](core-architecture-branch.md) | `feature/core-architecture` | Réglages, applications, middleware, modèles abstraits, vues réutilisables |
| [2. Authentification](auth-branch.md) | `feature/auth` | Utilisateur personnalisé, backends, sessions, mot de passe oublié, limites |
| [3. Catégories](categories-branch.md) | `feature/categories` | Modèles, migrations, formulaires, vues génériques, templates |
| [4. Produits](products-branch.md) | `feature/products` | Relations, contraintes, requêtes, recherche, cache, fichiers |
| [5. Clients](customers-branch.md) | `feature/customers` | Champs personnalisés, recherche, SQL, imports, traduction |
| [6. Commandes](orders-branch.md) | `feature/orders` | Services, transactions, verrous, formsets, signaux, asynchrone |
| [7. Rôles et permissions](roles-permissions-branch.md) | `feature/roles-permissions` | Groupes, permissions, migrations de données, contrôles système |
| [8. Jetons signés](token-management-branch.md) | `feature/token-management` | Activation de compte, liens signés, e-mail |
| [9. Utilisateurs](user-management-branch.md) | `feature/user-management` | Gérer les comptes sans danger, admin, contrôles avant déploiement |

## Référence

| Document | Contenu |
|---|---|
| [Glossaire](glossary.md) | Les mots utilisés dans cette documentation |
| [Architecture](architecture.md) | Applications, couches, traitement des requêtes |
| [Modèle de données](data-model.md) | Tables, champs, règles |
| [Guide d'utilisation](user-guide.md) | Pages, rôles et règles métier |
| [Requêtes HTTP](http-requests.md) | Rejouer l'application avec Insomnia ou IntelliJ |
| [Développement](development.md) | Tests, ajouter une fonctionnalité, conventions, branches |
| [Déploiement](deployment.md) | Docker, réglages de production, CI |

## À propos des extraits de code

Les extraits sont copiés du projet, en général sans leurs lignes `import`. Ils montrent le code
**final**, sur `develop` : une branche plus tardive améliore parfois ce qu'une précédente avait
introduit, et le chapitre le signale. Pour voir exactement ce qu'une branche a ajouté :

```bash
git diff feature/auth..feature/categories --stat
git diff feature/auth..feature/categories -- apps/catalog
```
