# HTTP requests

Three files at the root replay the main screens without clicking:

| File | Use |
|---|---|
| `django-tutorial.insomnia.yaml` | Collection to import into Insomnia |
| `http-requests.http` | Same requests for the IntelliJ HTTP Client |
| `http-client.env.json` | The `dev` environment of the `.http` file |

## Requests to an application without an API

A REST API answers JSON and often authenticates with a token. Here the pages answer HTML and expect
what a browser would send:

1. **The session cookie**, received at sign-in and sent back by the client.
2. **The CSRF token**, read from a page with a form and sent back in the `X-CSRFToken` header.
3. **A body encoded as a form**, not JSON.

## Example: creating a category

First a GET, whose script keeps the token:

`http-requests.http`

```
### New category form
GET {{baseUrl}}/categories/add/

> {%
  const text = String(response.body);
  { const m = text.match(new RegExp("name=\"csrfmiddlewaretoken\" value=\"([^\"]+)\"".replaceAll("{{run}}", client.global.get("run")))); if (m) client.global.set("csrf", m[1]); }
%}
```

Then the POST that sends it back:

`http-requests.http`

```
### Create a category
POST {{baseUrl}}/categories/add/
X-CSRFToken: {{csrf}}
Content-Type: application/x-www-form-urlencoded

category_name=Beverages {{run}}
```

`{{run}}` is a suffix chosen by the `Health check` request, so that names stay unique from one run to
the next. The following request finds the category and keeps its identifier in `categoryId`.

## Use

1. Start the application and MailHog, with an administrator (`create_dev_admin`).
2. **IntelliJ:** open `http-requests.http`, choose the `dev` environment.
   **Insomnia:** import the YAML file.
3. Run `Health check` first.
4. Run the folders from top to bottom.

| Folder | Content |
|---|---|
| Public | Health, catalogue, feed, sitemap, help |
| Registration | Sign up, read the email in MailHog, activate |
| Password reset | Ask for the link and set a new password |
| Session | Administrator sign-in, profile, dashboard |
| Categories, Products, Customers | Create, find, change, view |
| Orders | Create, change, confirm, cancel, delete, summary |
| Roles, Users | Manage roles, lock and delete an account |
| Cleaning up | Deletions, language switch, sign-out |

The three deletions of "Cleaning up" are **refused** on purpose: the category, product and customer
are still used. It shows the protection messages.

## Reading the answers

| Answer | Meaning |
|---|---|
| Redirect (302) then 200 | The action succeeded |
| 200 showing the form again | Input refused: the errors are in the HTML |
| 403 | Missing or outdated CSRF token, or missing permission |
| 404 | Identifier not set: run again the request that finds it |

The files use the example administrator of `.env.example`. If yours differs, change `adminEmail` and
`adminPassword` locally and do not commit a real password.
