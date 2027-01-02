# Django Tutorial documentation

English | [Français](../fr/README.md)

This documentation teaches Django 5.2 by explaining a complete store management application:
categories, products, customers, orders, users and roles, with server-rendered pages.

## Who it is for

You know basic Python (functions, classes, decorators) and basic web notions (URL, HTTP, HTML).
You do not need any Django experience.

## How to read it

1. Get the project running with [Installation](installation.md).
2. Read [Django from zero](django-basics.md): the vocabulary and the life of a request.
3. Follow the chapters in order. Each one matches a Git branch and adds one slice of the application.

| Chapter | Branch | You learn |
|---|---|---|
| [1. Foundations](core-architecture-branch.md) | `feature/core-architecture` | Settings, apps, middleware, abstract models, reusable views |
| [2. Authentication](auth-branch.md) | `feature/auth` | Custom user, backends, sessions, password reset, attempt limits |
| [3. Categories](categories-branch.md) | `feature/categories` | Models, migrations, forms, generic views, templates |
| [4. Products](products-branch.md) | `feature/products` | Relations, constraints, queries, search, cache, files |
| [5. Customers](customers-branch.md) | `feature/customers` | Custom fields, search, raw SQL, imports, translation |
| [6. Orders](orders-branch.md) | `feature/orders` | Services, transactions, locks, formsets, signals, async |
| [7. Roles and permissions](roles-permissions-branch.md) | `feature/roles-permissions` | Groups, permissions, data migrations, system checks |
| [8. Signed tokens](token-management-branch.md) | `feature/token-management` | Account activation, signed links, email |
| [9. Users](user-management-branch.md) | `feature/user-management` | Managing accounts safely, admin, deployment checks |

## Reference

| Document | Content |
|---|---|
| [Glossary](glossary.md) | The words used in this documentation |
| [Architecture](architecture.md) | Applications, layers, request handling |
| [Data model](data-model.md) | Tables, fields, rules |
| [User guide](user-guide.md) | Pages, roles and business rules |
| [HTTP requests](http-requests.md) | Replaying the application with Insomnia or IntelliJ |
| [Development](development.md) | Tests, adding a feature, conventions, branches |
| [Deployment](deployment.md) | Docker, production settings, CI |

## About the code excerpts

Excerpts are copied from the project, usually without their `import` lines. They show the **final**
code, on `develop`: a later branch sometimes improves what an earlier one introduced, and the
chapter says so. To see exactly what a branch added:

```bash
git diff feature/auth..feature/categories --stat
git diff feature/auth..feature/categories -- apps/catalog
```
