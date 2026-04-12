import re
from functools import wraps
from flask import session, jsonify
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

# -----------------------------------------------------------------
# Validation des entrées
# -----------------------------------------------------------------

def valider_email(email):
    """
    Vérifie que l'email respecte le format standard (ex. : user@domaine.com).
    Retourne True si valide, False sinon.
    """
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    return re.match(pattern, email) is not None


def valider_mot_de_passe(mot_de_passe):
    """
    Vérifie que le mot de passe respecte les critères minimaux :
    au moins 8 caractères.
    Retourne True si valide, False sinon.
    """
    return isinstance(mot_de_passe, str) and len(mot_de_passe) >= 8


def valider_entier_positif(valeur):
    """
    Vérifie qu'une valeur est un entier strictement positif.
    Utilisé pour valider les quantités et les identifiants reçus du frontend.
    """
    try:
        return int(valeur) > 0
    except (ValueError, TypeError):
        return False


# -----------------------------------------------------------------
# Hachage et vérification des mots de passe (bcrypt)
# -----------------------------------------------------------------

def hacher_mot_de_passe(mot_de_passe):
    """
    Hache le mot de passe avec bcrypt, qui intègre un sel aléatoire
    par hachage. Le résultat est stocké en base de données à la place
    du mot de passe en clair.
    """
    return bcrypt.generate_password_hash(mot_de_passe).decode('utf-8')


def verifier_mot_de_passe(mot_de_passe_clair, hash_stocke):
    """
    Compare le mot de passe soumis au hachage stocké en base de données,
    sans jamais reconstituer le mot de passe original.
    Retourne True si la correspondance est confirmée.
    """
    return bcrypt.check_password_hash(hash_stocke, mot_de_passe_clair)


# -----------------------------------------------------------------
# Décorateurs de contrôle d'accès
# -----------------------------------------------------------------

def login_requis(f):
    """
    Décorateur Flask : bloque l'accès à une route si l'utilisateur
    n'est pas connecté (absence de session active).
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'id_user' not in session:
            return jsonify({'erreur': 'Connexion requise'}), 401
        return f(*args, **kwargs)
    return decorated


def admin_requis(f):
    """
    Décorateur Flask : bloque l'accès à une route si l'utilisateur
    connecté n'a pas le rôle 'admin'. Appliqué à toutes les routes
    d'administration (gestion des produits, consultation des commandes).
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'id_user' not in session:
            return jsonify({'erreur': 'Connexion requise'}), 401
        if session.get('role') != 'admin':
            return jsonify({'erreur': 'Accès réservé aux administrateurs'}), 403
        return f(*args, **kwargs)
    return decorated