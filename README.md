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