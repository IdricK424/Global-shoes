# Global-shoes
Projet de GLO-2005

## Installation

1. Installer Python et XAMPP
2. Lancer MySQL dans XAMPP
3. Vérifier/modifier `src/config.py` avec tes identifiants MySQL (par défaut : `root` sans mot de passe sous XAMPP)
4. Importer les fichiers SQL dans cet ordre via phpMyAdmin ou la ligne de commande :
   - `src/database/schema.sql` — crée la base de données et toutes les tables
   - `src/database/procedures.sql` — crée les procédures stockées
   - `src/database/views.sql` — crée les vues
   - `src/database/indexes.sql` — crée les index
   - `src/database/data_full.sql` — insère les données de test (utilisateurs, produits, commandes)
5. Installer les dépendances : `pip install flask flask-bcrypt mysql-connector-python`
6. Lancer depuis le dossier `src/` : `python app.py`
7. Accéder à : http://127.0.0.1:5000/page/connexion

## Comptes de test

### Compte administrateur

Inclus dans `data_full.sql` :

| Champ    | Valeur          |
|----------|-----------------|
| Email    | admin@admin.com |
| Password | admin123        |

Si la connexion admin échoue (base modifiée), regénérer le compte avec :

```bash
python src/create_admin.py
```

### Comptes clients

Tous les comptes clients de `data_full.sql` utilisent le même mot de passe :

| Champ    | Valeur                          |
|----------|---------------------------------|
| Email    | marc.lefebvre1@example.com      |
| Password | pass123                         |

Les autres emails suivent le même format : `prenom.nom<N>@example.com` (ex. `julie.gagnon2@example.com`, `alex.tremblay3@example.com`, etc.).

### Panneau d'administration

Accessible via `/page/admin` après connexion en tant qu'admin. Comprend :

- **Tableau de bord** — statistiques globales (commandes totales, en attente, revenus)
- **Commandes** — liste de toutes les commandes, changement de statut et annulation directe
- **Ajouter un produit** — formulaire complet (nom, prix, genre, catégorie, marque, fournisseur)
- **Gérer les stocks** — mise à jour des quantités par produit et entrepôt

Depuis les pages de la boutique (catalogue, panier, commandes), un lien **Administration** apparaît automatiquement dans la barre de navigation lorsque l'utilisateur connecté est admin.

## Réinitialisation de la base de données

Pour remettre la base de données à zéro (supprime toutes les données et recrée la structure vide), exécuter les fichiers dans cet ordre :

1. `src/database/reset_all.sql` — supprime et recrée la base de données avec toutes les tables vides
2. `src/database/procedures.sql` — recrée les procédures stockées
3. `src/database/views.sql` — recrée les vues
4. `src/database/indexes.sql` — recrée les index
5. `src/database/data_full.sql` — réinsère les données de base (ou `data.sql` pour un jeu de données minimal)

Via la ligne de commande :
```bash
mysql -u root -p < src/database/reset_all.sql
mysql -u root -p < src/database/procedures.sql
mysql -u root -p < src/database/views.sql
mysql -u root -p < src/database/indexes.sql
mysql -u root -p < src/database/data_full.sql
```

## Tests

Les tests couvrent toutes les routes d'administration (`/admin/*`) et vérifient le contrôle d'accès, la validation des entrées et la gestion des erreurs. Aucune connexion MySQL n'est requise — la base de données est simulée.

### Installation de pytest

```bash
pip install pytest
```

### Lancer les tests

```bash
# Depuis la racine du projet
python -m pytest -v
```

### Ce qui est testé

| Classe | Routes couvertes |
|---|---|
| `TestControleAcces` | Toutes les routes `/admin/*` — non connecté → 401, rôle client → 403 |
| `TestGetToutesCommandes` | `GET /admin/commandes` |
| `TestMettreAJourStatutCommande` | `PUT /admin/commande/<id>/statut` |
| `TestGetStocks` | `GET /admin/stocks` |
| `TestMettreAJourStock` | `PUT /admin/stock/<id_produit>` |
| `TestAjouterProduit` | `POST /admin/produit` |

---

## Utilisation de l'IA dans le projet

### Rôle de l'IA dans le développement

L'IA (Claude Code, d'Anthropic) a été utilisée comme **assistant de développement** tout au long du projet, jamais comme auteur autonome. Chaque contribution a été relue, comprise et validée par l'équipe avant intégration.

Il est important de noter que ce projet a été réalisé par **deux personnes seulement**, alors que la charge de travail prévue par l'énoncé était calibrée pour une équipe de quatre. L'utilisation de l'IA a partiellement compensé cet écart, en permettant à deux développeurs de couvrir une surface de travail normalement répartie sur le double de personnes — sans pour autant substituer la compréhension, la prise de décision et la validation humaine décrites dans les sections suivantes.

### 1. Génération et structuration du code backend

**Flask & routes API (`app.py`)**

L'IA a aidé à concevoir la structure REST de l'application : séparation claire entre les routes HTML (`/page/*`) et les routes API (`/api/*`, `/admin/*`), choix des codes HTTP appropriés (200, 201, 400, 401, 403, 409, 500), et cohérence des réponses JSON (`message` vs `erreur`).

**Module d'authentification (`auth.py`)**

L'IA a suggéré l'utilisation de décorateurs Python (`@login_requis`, `@admin_requis`) pour centraliser le contrôle d'accès, évitant la duplication de vérifications de session dans chaque route. Elle a aussi orienté vers `flask-bcrypt` pour le hachage des mots de passe avec sel automatique.

**Validation des entrées**

L'IA a identifié les vecteurs d'injection et de données corrompues : validation de l'email par regex, vérification que les IDs étrangers sont des entiers positifs avant tout appel SQL, et ajout de limites logiques sur tous les champs du formulaire produit (prix maximal, longueurs de chaînes, valeurs de genre autorisées).

### 2. Conception de la base de données

**Schéma SQL (`schema.sql`)**

L'IA a proposé les contraintes d'intégrité directement dans le DDL : `CHECK (quantite > 0)` sur `Panier_Produit`, `CHECK (quantite >= 0)` sur `Stock`, `CHECK (note BETWEEN 1 AND 5)` sur `Avis`, et l'utilisation de types `ENUM` pour les champs à valeurs fixes (`statut`, `role`). Ces contraintes constituent une dernière ligne de défense indépendante du code applicatif.

**Procédures stockées (`procedures.sql`)**

L'IA a rédigé les procédures en expliquant les choix : `ON DUPLICATE KEY UPDATE` dans `ajouter_au_panier` pour éviter les doublons sans vérification préalable, `SIGNAL SQLSTATE` pour remonter des erreurs métier depuis MySQL, et calcul du total de commande directement en SQL plutôt qu'en Python pour garantir la cohérence.

**Vues (`views.sql`)**

Les vues ont été générées avec l'IA pour dénormaliser les données fréquemment jointes (`vue_produits_complets`, `vue_panier_complet`, `vue_commandes_details`), réduisant la complexité des requêtes dans le code Python.

**Index (`indexes.sql`)**

L'IA a recommandé les index sur les clés étrangères les plus sollicitées (filtres sur `id_categorie`, `id_user`, `id_produit`) pour éviter des full scans sur les tables de liaison.

### 3. Tests automatisés (`test_admin.py`)

L'IA a généré la suite de tests en suivant une logique méthodique :
- **Contrôle d'accès en premier** : vérifier que toutes les routes admin sont protégées avant de tester leur logique (401 sans session, 403 avec rôle `client`)
- **Paramétisation** (`@pytest.mark.parametrize`) pour couvrir plusieurs valeurs invalides sans duplication de code
- **Isolation complète** : `unittest.mock.patch` sur `execute_query` et `call_procedure` pour ne pas dépendre d'une base MySQL active pendant les tests

### 4. Frontend (`admin.html`, pages HTML)

L'IA a proposé la double validation des formulaires : attributs HTML natifs (`min`, `max`, `maxlength`) pour un retour immédiat à l'utilisateur, complétés par des vérifications JavaScript avant l'envoi, elles-mêmes doublées par la validation Python côté serveur. Ce principe de **défense en profondeur** garantit qu'aucune couche seule n'est un point de défaillance unique.

### 5. Contribution humaine et supervision

Si l'IA a accéléré l'écriture de nombreuses parties du code, l'essentiel des décisions structurantes, métier et pédagogiques a reposé sur l'équipe. Cette section détaille concrètement ce que l'IA ne pouvait pas faire seule.

**Définition du domaine métier**

L'IA ne connaît pas le contexte de Global Shoes. C'est l'équipe qui a défini les entités du domaine (Produit, Commande, Panier, Stock, Retour, Avis, Livraison), leurs relations, et les règles d'affaire associées : un panier appartient à un utilisateur et persiste entre les sessions, une commande ne peut être annulée qu'avant livraison, un retour est lié à une commande et non à un produit individuel. Ces choix reflètent une compréhension du domaine e-commerce que l'IA ne pouvait qu'accompagner, pas initier.

**Choix technologiques**

Le choix de Flask (plutôt que Django ou FastAPI), de MySQL via XAMPP (plutôt que PostgreSQL ou SQLite), et d'une architecture sans ORM (requêtes SQL directes via `mysql-connector-python`) ont été décidés par l'équipe en fonction des contraintes du cours GLO-2005 et des technologies enseignées. L'IA a travaillé dans ce cadre imposé, sans le remettre en question.

**Modélisation de la base de données**

Le schéma relationnel final est le résultat d'un travail de modélisation humain. Les décisions de normalisation (séparer `Categorie`, `Marque` et `Fournisseur` en tables distinctes plutôt que de stocker leurs noms directement dans `Produit`), le choix de la clé primaire composite sur `Panier_Produit`, et la décision d'inclure un champ `total` dénormalisé dans `Commande` (pour conserver l'historique même si les prix changent) sont des jugements de conception que l'équipe a portés. L'IA a pu suggérer des contraintes SQL, mais la structure des tables elle-même traduit des décisions humaines sur ce que le système doit modéliser.

**Logique de la procédure `creer_commande`**

La décision de calculer le total de la commande directement dans la procédure stockée MySQL, plutôt qu'en Python, est un choix d'architecture discuté en équipe : cela garantit que le total est toujours cohérent avec les prix au moment de la commande, même si une requête concurrente modifie un prix entre-temps. Ce raisonnement sur la cohérence des données sous charge concurrente est issu de la réflexion de l'équipe, pas d'une suggestion spontanée de l'IA.

**Vérification du stock avant la commande**

La route `POST /commande` vérifie le stock de **tous** les articles avant de modifier quoi que ce soit, plutôt que de vérifier et décrémenter article par article. Ce choix évite un état incohérent où une partie de la commande est confirmée mais une autre est bloquée faute de stock. C'est l'équipe qui a identifié ce cas limite et exigé cette approche transactionnelle, l'IA s'étant contentée de l'implémenter.

**Définition des limites métier**

Les bornes de validation (prix entre 0,01 $ et 9 999,99 $, stock entre 0 et 99 999 unités, description limitée à 2 000 caractères) ne sont pas des valeurs techniques — elles traduisent une connaissance du domaine. L'IA ne peut pas savoir qu'une boutique de chaussures ne vend pas de produits à 50 000 $, ni qu'un entrepôt ne stocke pas un million de paires du même modèle. Ce sont des décisions que l'équipe a prises et que l'IA a ensuite encodées.

**Conception des tests**

L'IA a généré le code des tests, mais c'est l'équipe qui a défini **ce qu'il fallait tester** : l'importance de vérifier le contrôle d'accès sur chaque route admin, les cas limites à couvrir (statuts invalides, IDs négatifs, champs vides, JSON malformé), et le choix de simuler la base de données plutôt que d'en instancier une réelle. Ces décisions de stratégie de test relèvent du jugement humain sur les risques du système.

**Relecture et correction des suggestions de l'IA**

Toutes les suggestions de l'IA ont été évaluées. Certaines ont été simplifiées (validations jugées trop défensives pour le contexte du cours), d'autres refusées (ajout de fonctionnalités hors périmètre), d'autres encore corrigées lorsqu'elles ne correspondaient pas exactement au comportement attendu. La responsabilité du code livré appartient entièrement à l'équipe.

### Résumé

| Tâche | Contribution IA |
|---|---|
| Structure REST de l'API | Proposition + explication des choix |
| Authentification & décorateurs | Génération guidée |
| Validation des entrées | Génération + itération à la demande |
| Schéma SQL & contraintes | Proposition + justification |
| Procédures stockées | Génération avec commentaires explicatifs |
| Suite de tests pytest | Génération complète, revue humaine |
| Validation frontend (HTML + JS) | Génération, limites fixées par l'équipe |