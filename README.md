# Global-shoes
Projet de GLO-2005

## Installation

1. Installer Python et XAMPP
2. Lancer MySQL dans XAMPP
3. Copier config.example.py en config.py et remplir les identifiants
4. Importer les fichiers SQL dans cet ordre :
   - database/schema.sql
   - database/procedures.sql
   - database/views.sql
   - database/indexes.sql
   - database/data_full.sql
5. Installer les dépendances : pip install flask flask-bcrypt mysql-connector-python
6. Lancer : python app.py
7. Accéder à : http://127.0.0.1:5000/page/connexion