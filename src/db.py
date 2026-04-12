import mysql.connector
from mysql.connector import Error

# Configuration de la connexion à la base de données
DB_CONFIG = {
    'host': 'localhost',
    'database': 'boutique',  # Nom exact de ta BD dans phpMyAdmin
    'user': 'root',          # Ton utilisateur MySQL
    'password': ''           # Ton mot de passe (vide par défaut avec XAMPP)
}

def get_connection():
    """
    Crée et retourne une connexion à la base de données MySQL.
    Lève une exception si la connexion échoue.
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise Exception(f"Erreur de connexion à la base de données : {e}")


def execute_query(query, params=None, fetch=False):
    """
    Exécute une requête paramétrée sur la base de données.

    - query  : chaîne SQL avec des placeholders %s
    - params : tuple des valeurs à lier (prévient les injections SQL)
    - fetch  : si True, retourne les résultats ; sinon retourne l'id inséré

    Toutes les valeurs sont transmises via params et jamais concaténées
    directement dans la chaîne SQL, ce qui empêche structurellement
    toute injection SQL.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch:
            return cursor.fetchall()
        else:
            conn.commit()
            return cursor.lastrowid

    except Error as e:
        if conn:
            conn.rollback()
        raise Exception(f"Erreur lors de l'exécution de la requête : {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def call_procedure(proc_name, params=()):
    """
    Appelle une procédure stockée MySQL avec les paramètres fournis.
    Utilisé pour ajouter_au_panier, creer_commande, mettre_a_jour_stock,
    et ajouter_produit.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, params)
        conn.commit()

        # Récupère les résultats si la procédure en retourne
        results = []
        for result in cursor.stored_results():
            results.extend(result.fetchall())
        return results

    except Error as e:
        if conn:
            conn.rollback()
        raise Exception(f"Erreur lors de l'appel à la procédure {proc_name} : {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()