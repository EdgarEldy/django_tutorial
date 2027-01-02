# User guide

This guide follows the application as it is used. Start it with [Installation](installation.md), then
load the sample data.

## Finding your way

- **Sidebar:** the screens your role gives access to.
- **Toolbar:** language (English or French), light or dark theme, your account menu.
- **Lists:** a creation button at the top, a three-dot menu on each row.
- **Modals:** creation, edit and deletion open over the list. Escape, the cross or a click outside
  close them.

## Roles

| Action | Visitor | `USER` | `ADMIN` |
|---|---|---|---|
| See categories and active products | yes | yes | yes |
| Manage the catalogue | no | no | yes |
| See and manage customers | no | no | yes |
| See every order | no | no | yes |
| See the orders one created | no | yes | yes |
| Manage roles and users | no | no | yes |

`USER` is given at registration. An administrator can compose other roles, for instance a "Sales"
role allowed to read customers and create orders.

## Creating your account

1. Open `/accounts/register/` and enter first name, last name, username, email and password (at least
   8 characters with a letter, a digit and a symbol).
2. The next page asks you to check your email. In development: http://localhost:8025/.
3. Click the activation link, valid one hour. Once expired, the page offers to send another.
4. Sign in with your username **or** your email.

**Forgotten password:** "forgot password" on the sign-in screen, then the link received. The page
answers the same whether the address exists or not.

**After several failures:** 5 from one address block it for a while; 10 from at least 3 addresses
within an hour lock the account, which an administrator unlocks.

## A full scenario: from category to order

Signed in as administrator:

1. **Categories**, create "Beverages".
2. **Products**, create "Coffee" in it, price 12.50. You may attach a PDF datasheet of 2 MB at most.
3. **Customers**, create a customer. The telephone has 6 to 15 digits, the email is unique.
4. **Orders**, create: pick the customer, add lines (product and quantity). The server computes
   prices and total.
5. Open the order and **confirm** it: the customer receives an email.

## The life of an order

```mermaid
stateDiagram-v2
    [*] --> PENDING : creation
    PENDING --> CONFIRMED : confirm
    PENDING --> CANCELLED : cancel
    CONFIRMED --> CANCELLED : cancel
```

| Status | Edit | Delete | Confirm | Cancel |
|---|---|---|---|---|
| Pending | yes | yes | yes | yes |
| Confirmed | no | no | no | yes |
| Cancelled | no | no | no | no |

The page of an order shows its lines and history.

## Searching and filtering

| List | Criteria |
|---|---|
| Categories | Name |
| Products | Category, name, words of name and description, minimum and maximum price, order |
| Customers | Words of first name, last name and email |
| Orders | Customer, product, status |

The word search of products understands English variants of a word, as the index is configured for
English.

## Dashboard and summary

The home page shows, to those who may read orders and customers, the number of categories, active
products and customers, the confirmed sales of the last six months and the five latest orders.
`/orders/summary/` totals orders per status.

## Messages you may meet

| Situation | Reason |
|---|---|
| A category cannot be deleted | It holds products |
| A product cannot be deleted | It is in an order: deactivate it |
| A customer cannot be deleted | They have orders |
| Page 403 | Your role lacks the permission |
| Page 404 on an order | It does not exist, or it is not yours |

## Administration

- **Users** (`/users/`): name, email, roles, lock, deletion. Nobody can lock or delete themselves.
- **Roles** (`/roles/`): one only grants permissions one holds; `ADMIN` and `USER` cannot be renamed
  or deleted.
- **Django admin** (`/admin/`): for `is_staff` accounts. The help page is edited there.
