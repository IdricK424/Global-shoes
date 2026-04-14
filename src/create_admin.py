"""
Crée ou met à jour le compte administrateur dans la base de données.

Usage :
    python src/create_admin.py

Identifiants créés :
    Email    : admin@admin.com
    Password : admin123
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flask_bcrypt import Bcrypt
import mysql.connector
from config import DB_CONFIG

app = Flask(__name__)
bcrypt = Bcrypt(app)

with app.app_context():
    EMAIL    = 'admin@admin.com'
    PASSWORD = 'admin123'

    hash_mdp = bcrypt.generate_password_hash(PASSWORD).decode('utf-8')

    conn   = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    cursor.execute("SELECT id_user FROM Utilisateur WHERE email = %s", (EMAIL,))
    existant = cursor.fetchone()

    if existant:
        cursor.execute(
            "UPDATE Utilisateur SET mot_de_passe = %s, role = 'admin' WHERE email = %s",
            (hash_mdp, EMAIL)
        )
        print(f"Compte admin mis à jour.")
    else:
        cursor.execute(
            """INSERT INTO Utilisateur (nom, prenom, email, adresse, mot_de_passe, role)
               VALUES (%s, %s, %s, %s, %s, 'admin')""",
            ('Admin', 'Global', EMAIL, '1 Rue de l\'Administration, Quebec', hash_mdp)
        )
        print(f"Compte admin créé.")

    conn.commit()
    cursor.close()
    conn.close()

    print(f"\n  Email    : {EMAIL}")
    print(f"  Password : {PASSWORD}")
    print("\nVous pouvez maintenant vous connecter sur /page/connexion")
