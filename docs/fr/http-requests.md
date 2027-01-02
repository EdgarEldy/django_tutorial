# Requêtes HTTP

Trois fichiers à la racine rejouent les principaux écrans sans cliquer :

| Fichier | Usage |
|---|---|
| `django-tutorial.insomnia.yaml` | Collection à importer dans Insomnia |
| `http-requests.http` | Les mêmes requêtes pour le client HTTP d'IntelliJ |
| `http-client.env.json` | L'environnement `dev` du fichier `.http` |

## Interroger une application sans API

Une API REST répond en JSON et s'authentifie souvent par jeton. Ici les pages répondent en HTML et
attendent ce qu'un navigateur enverrait :

1. **Le cookie de session**, reçu à la connexion et renvoyé automatiquement par le client.
2. **Le jeton CSRF**, lu dans une page à formulaire et renvoyé dans l'en-tête `X-CSRFToken`.
3. **Un corps encodé comme un formulaire**, et non du JSON.

## Exemple : créer une catégorie

D'abord un GET, dont le script retient le jeton :

`http-requests.http`

```
### New category form
GET {{baseUrl}}/categories/add/

> {%
  const text = String(response.body);
  { const m = text.match(new RegExp("name=\"csrfmiddlewaretoken\" value=\"([^\"]+)\"".replaceAll("{{run}}", client.global.get("run")))); if (m) client.global.set("csrf", m[1]); }
%}
```

Puis le POST qui le renvoie :

`http-requests.http`

```
### Create a category
POST {{baseUrl}}/categories/add/
X-CSRFToken: {{csrf}}
Content-Type: application/x-www-form-urlencoded

category_name=Beverages {{run}}
```

`{{run}}` est un suffixe choisi par la requête `Health check`, pour que les noms restent uniques
d'une exécution à l'autre. La requête suivante cherche la catégorie et retient son identifiant dans
`categoryId`.

## Utilisation

1. Démarrez l'application et MailHog, avec un administrateur (`create_dev_admin`).
2. **IntelliJ :** ouvrez `http-requests.http`, choisissez l'environnement `dev`.
   **Insomnia :** importez le fichier YAML.
3. Lancez d'abord `Health check`.
4. Lancez les dossiers de haut en bas.

| Dossier | Contenu |
|---|---|
| Public | Santé, catalogue, flux, plan du site, aide |
| Registration | Inscription, lecture de l'e-mail dans MailHog, activation |
| Password reset | Demande du lien et nouveau mot de passe |
| Session | Connexion administrateur, profil, tableau de bord |
| Categories, Products, Customers | Créer, retrouver, modifier, consulter |
| Orders | Créer, modifier, confirmer, annuler, supprimer, synthèse |
| Roles, Users | Gérer les rôles, verrouiller et supprimer un compte |
| Cleaning up | Suppressions, changement de langue, déconnexion |

Les trois suppressions de « Cleaning up » sont **refusées** volontairement : la catégorie, le produit
et le client sont encore utilisés. C'est l'occasion de voir les messages de protection.

## Lire les réponses

| Réponse | Signification |
|---|---|
| Redirection (302) puis 200 | L'action a réussi |
| 200 qui réaffiche le formulaire | Saisie refusée : les erreurs sont dans le HTML |
| 403 | Jeton CSRF absent ou périmé, ou permission manquante |
| 404 | Identifiant non renseigné : relancez la requête qui le cherche |

Les fichiers utilisent l'administrateur d'exemple de `.env.example`. Si le vôtre diffère, changez
`adminEmail` et `adminPassword` en local et ne commitez pas un vrai mot de passe.
