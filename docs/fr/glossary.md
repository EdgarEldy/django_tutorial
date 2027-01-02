# Glossaire

| Terme | Définition |
|---|---|
| **Administration (admin)** | Interface de gestion produite par Django à partir des modèles, sur `/admin/` |
| **Application (app)** | Paquet Python portant un domaine, déclaré dans `INSTALLED_APPS` |
| **ASGI / WSGI** | Les deux interfaces entre un serveur web et Django : asynchrone et synchrone |
| **Authentification** | Vérifier qui est le visiteur |
| **Autorisation** | Décider ce qu'un utilisateur peut faire |
| **Backend d'authentification** | Classe qui trouve l'utilisateur correspondant à des identifiants |
| **Cache** | Stockage temporaire de valeurs coûteuses à calculer |
| **Cascade (branches)** | Fusion de chaque branche de fonctionnalité dans la suivante |
| **Contexte** | Les valeurs qu'une vue transmet à un template |
| **Context processor** | Fonction qui ajoute des valeurs à tous les templates |
| **Contrainte** | Règle imposée par la base : unicité, vérification, clé étrangère |
| **Fixture** | Fichier de données d'exemple chargé avec `loaddata` |
| **Formset** | Plusieurs exemplaires d'un formulaire traités ensemble |
| **Formulaire / ModelForm** | Validation des données envoyées ; un `ModelForm` découle d'un modèle |
| **Fragment** | Morceau de page HTML, renvoyé pour une modale |
| **Groupe** | Ensemble de permissions donné à des utilisateurs ; ici, un rôle |
| **Jeton CSRF** | Secret prouvant qu'un formulaire vient de votre propre site |
| **Jeton signé** | Texte dont le serveur peut vérifier qu'il n'a pas été modifié |
| **Manager / QuerySet** | Point d'entrée et requête chaînable d'un modèle |
| **Middleware** | Code qui enveloppe chaque requête et chaque réponse |
| **Migration** | Changement versionné du schéma de la base |
| **Migration de données** | Migration qui modifie des lignes et non le schéma |
| **Mixin** | Petite classe qui ajoute un comportement par héritage |
| **Modèle** | Classe Python associée à une table |
| **Modèle proxy** | Seconde vision Python de la même table |
| **Nom d'URL** | Étiquette servant à construire une URL sans écrire son chemin |
| **ORM** | Couche qui traduit objets et requêtes Python en SQL |
| **Permission** | Droit d'effectuer une action sur un modèle |
| **Point de sauvegarde** | Repère dans une transaction, annulable à lui seul |
| **Problème N+1** | Une requête pour une liste, puis une de plus par ligne |
| **Commande de gestion** | Commande lancée avec `manage.py` |
| **Sélecteur** | Fonction portant une lecture complexe (convention du projet) |
| **Service** | Fonction portant une écriture et ses règles (convention du projet) |
| **Session** | Données gardées côté serveur pour un visiteur, retrouvées grâce à un cookie |
| **Signal** | Message émis quand un évènement se produit, reçu par des fonctions |
| **Fichiers statiques / média** | Fichiers de l'application / fichiers envoyés par les utilisateurs |
| **Template** | Fichier HTML avec variables, balises et filtres |
| **Transaction** | Groupe d'écritures qui réussissent toutes ou échouent toutes |
| **Vue** | Fonction ou classe qui répond à une requête |
| **Vue générique** | Classe de vue prête à l'emploi : liste, détail, création, modification, suppression |
