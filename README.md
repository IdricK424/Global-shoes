# Global-shoes
Projet de GLO-2005

## Installation

1. Installer Python et XAMPP
2. Lancer MySQL dans XAMPP
3. Copier config_example.py en config.py et remplir les identifiants
4. Importer les fichiers SQL dans cet ordre :
   - `src/database/schema.sql`
   - `src/database/procedures.sql`
   - `src/database/views.sql`
   - `src/database/indexes.sql`
   - `src/database/data_full.sql`
5. Installer les dépendances : `pip install flask flask-bcrypt mysql-connector-python`
6. Lancer : `python app.py`
7. Accéder à : http://127.0.0.1:5000/page/connexion

## Compte administrateur

Le fichier `src/database/data_full.sql` inclut déjà un compte admin. Si la base de données a été modifiée (par exemple par `fix_passwords.py`) ou si la connexion admin échoue, regénérez le compte avec :

```bash
python src/create_admin.py
```

Identifiants créés ou remis à jour :

| Champ    | Valeur            |
|----------|-------------------|
| Email    | admin@admin.com   |
| Password | admin123          |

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