# fix_passwords.py
from flask_bcrypt import Bcrypt
import mysql.connector

bcrypt = Bcrypt()

conn = mysql.connector.connect(
    host='localhost',
    database='boutique',
    user='root',
    password=''
)
cursor = conn.cursor()

# Définit un mot de passe uniforme pour tous les utilisateurs existants
nouveau_hash = bcrypt.generate_password_hash('motdepasse123').decode('utf-8')
cursor.execute("UPDATE Utilisateur SET mot_de_passe = %s", (nouveau_hash,))

conn.commit()
cursor.close()
conn.close()
print("Mots de passe mis à jour. Nouveau mot de passe : motdepasse123")