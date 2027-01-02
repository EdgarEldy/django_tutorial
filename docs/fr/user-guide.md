# Guide d'utilisation

Ce guide suit l'application comme on l'utilise. Lancez-la d'abord avec
[Installation](installation.md), puis chargez les données d'exemple.

## Se repérer

- **Barre latérale :** les écrans auxquels votre rôle donne accès.
- **Barre supérieure :** langue (anglais ou français), thème clair ou sombre, menu de votre compte.
- **Listes :** un bouton de création en haut, un menu à trois points sur chaque ligne.
- **Modales :** création, modification et suppression s'ouvrent au-dessus de la liste. Échap, la
  croix ou un clic à l'extérieur les ferment.

## Les rôles

| Action | Visiteur | `USER` | `ADMIN` |
|---|---|---|---|
| Voir catégories et produits actifs | oui | oui | oui |
| Gérer le catalogue | non | non | oui |
| Voir et gérer les clients | non | non | oui |
| Voir toutes les commandes | non | non | oui |
| Voir les commandes qu'on a saisies | non | oui | oui |
| Gérer rôles et utilisateurs | non | non | oui |

`USER` est donné à l'inscription. Un administrateur peut composer d'autres rôles, par exemple un rôle
« Vente » autorisé à lire les clients et à créer des commandes.

## Créer son compte

1. Ouvrez `/accounts/register/` et saisissez prénom, nom, nom d'utilisateur, e-mail et mot de passe
   (8 caractères au moins, avec une lettre, un chiffre et un symbole).
2. La page suivante vous demande de consulter vos e-mails. En développement : http://localhost:8025/.
3. Cliquez le lien d'activation, valable une heure. Expiré, la page propose d'en renvoyer un.
4. Connectez-vous avec votre nom d'utilisateur **ou** votre e-mail.

**Mot de passe oublié :** « mot de passe oublié » sur l'écran de connexion, puis le lien reçu. La
page répond la même chose que l'adresse existe ou non.

**Après plusieurs échecs :** 5 depuis une même adresse la bloquent un moment ; 10 depuis au moins
3 adresses en une heure verrouillent le compte, qu'un administrateur déverrouille.

## Scénario complet : de la catégorie à la commande

Connecté en administrateur :

1. **Catégories**, créer « Boissons ».
2. **Produits**, créer « Café » dans cette catégorie, prix 12,50. Vous pouvez joindre une fiche
   technique PDF de 2 Mo au plus.
3. **Clients**, créer un client. Le téléphone compte 6 à 15 chiffres, l'e-mail est unique.
4. **Commandes**, créer : choisissez le client, ajoutez des lignes (produit et quantité). Les prix et
   le total sont calculés par le serveur.
5. Ouvrez la commande et **confirmez-la** : le client reçoit un e-mail.

## La vie d'une commande

```mermaid
stateDiagram-v2
    [*] --> PENDING : création
    PENDING --> CONFIRMED : confirmer
    PENDING --> CANCELLED : annuler
    CONFIRMED --> CANCELLED : annuler
```

| Statut | Modifier | Supprimer | Confirmer | Annuler |
|---|---|---|---|---|
| En attente | oui | oui | oui | oui |
| Confirmée | non | non | non | oui |
| Annulée | non | non | non | non |

La page d'une commande montre ses lignes et son historique.

## Rechercher et filtrer

| Liste | Critères |
|---|---|
| Catégories | Nom |
| Produits | Catégorie, nom, mots du nom et de la description, prix minimal et maximal, tri |
| Clients | Mots du prénom, du nom et de l'e-mail |
| Commandes | Client, produit, statut |

La recherche par mots des produits comprend les variantes anglaises d'un mot, car l'index est
configuré pour l'anglais.

## Tableau de bord et synthèse

L'accueil affiche, à qui peut lire les commandes et les clients, le nombre de catégories, de produits
actifs et de clients, les ventes confirmées des six derniers mois et les cinq dernières commandes.
`/orders/summary/` totalise les commandes par statut.

## Messages que vous pouvez rencontrer

| Situation | Raison |
|---|---|
| Catégorie impossible à supprimer | Elle contient des produits |
| Produit impossible à supprimer | Il figure dans une commande : désactivez-le |
| Client impossible à supprimer | Il a des commandes |
| Page 403 | Votre rôle n'a pas la permission |
| Page 404 sur une commande | Elle n'existe pas, ou ce n'est pas la vôtre |

## Administrer

- **Utilisateurs** (`/users/`) : nom, e-mail, rôles, verrouillage, suppression. Personne ne peut se
  verrouiller ou se supprimer soi-même.
- **Rôles** (`/roles/`) : on n'accorde que des permissions qu'on possède ; `ADMIN` et `USER` ne se
  renomment ni ne se suppriment.
- **Administration Django** (`/admin/`) : réservée aux comptes `is_staff`. On y modifie aussi la
  page d'aide.
