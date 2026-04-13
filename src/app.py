# noinspection PyInterpreter
from flask import Flask, request, jsonify, session, render_template, redirect
from flask_bcrypt import Bcrypt
from db import execute_query, call_procedure
from auth import (
    bcrypt, login_requis, admin_requis,
    valider_email, valider_mot_de_passe, valider_entier_positif,
    hacher_mot_de_passe, verifier_mot_de_passe
)

app = Flask(__name__)
app.secret_key = 'cle_secrete_a_changer_en_production'
bcrypt.init_app(app)

from flask import render_template, redirect

# --- Route GET : sert la page HTML ---
@app.route('/')
def index():
    return redirect('/page/connexion')

@app.route('/page/connexion', methods=['GET'])
def page_connexion():
    return render_template('connexion.html')

@app.route('/page/catalogue', methods=['GET'])
def page_catalogue():
    return render_template('catalogue.html')

@app.route('/page/produit/<int:id_produit>', methods=['GET'])
def page_produit(id_produit):
    return render_template('produit.html')

@app.route('/page/panier', methods=['GET'])
def page_panier():
    return render_template('panier.html')

@app.route('/page/commandes', methods=['GET'])
def page_commandes():
    return render_template('commandes.html')

@app.route('/api/commandes', methods=['GET'])
@login_requis
def api_get_commandes():
    return get_commandes_utilisateur()

@app.route('/page/admin', methods=['GET'])
def page_admin():
    return render_template('admin.html')

# Routes API avec préfixe /api/ pour éviter les conflits avec les pages HTML
@app.route('/api/panier', methods=['GET'])
@login_requis
def api_get_panier():
    return get_panier()  # Appelle la fonction existante

@app.route('/api/produits', methods=['GET'])
def api_get_produits():
    return get_produits()

# =================================================================
# AUTHENTIFICATION
# =================================================================

@app.route('/inscription', methods=['POST'])
def inscription():
    """
    Inscription d'un nouvel utilisateur.
    Valide le format de l'email et la longueur du mot de passe avant
    toute interaction avec la base de données. Le mot de passe est
    haché avec bcrypt avant insertion — jamais stocké en clair.
    """
    try:
        donnees = request.get_json()
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400

        nom      = donnees.get('nom', '').strip()
        prenom   = donnees.get('prenom', '').strip()
        email    = donnees.get('email', '').strip()
        adresse  = donnees.get('adresse', '').strip()
        mdp      = donnees.get('mot_de_passe', '')

        # Validation des champs obligatoires
        if not all([nom, prenom, email, mdp]):
            return jsonify({'erreur': 'Tous les champs obligatoires doivent être remplis'}), 400
        if not valider_email(email):
            return jsonify({'erreur': 'Format d\'email invalide'}), 400
        if not valider_mot_de_passe(mdp):
            return jsonify({'erreur': 'Le mot de passe doit contenir au moins 8 caractères'}), 400

        # Vérification de l'unicité de l'email avant insertion
        existant = execute_query(
            "SELECT id_user FROM Utilisateur WHERE email = %s",
            (email,), fetch=True
        )
        if existant:
            return jsonify({'erreur': 'Cet email est déjà utilisé'}), 409

        # Hachage bcrypt du mot de passe — le hash est stocké, jamais le mot de passe en clair
        hash_mdp = hacher_mot_de_passe(mdp)

        execute_query(
            "INSERT INTO Utilisateur (nom, prenom, email, adresse, mot_de_passe) VALUES (%s, %s, %s, %s, %s)",
            (nom, prenom, email, adresse, hash_mdp)
        )
        return jsonify({'message': 'Inscription réussie'}), 201

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/connexion', methods=['POST'])
def connexion():
    """
    Connexion d'un utilisateur existant.
    Compare le mot de passe soumis au hachage bcrypt stocké en base,
    sans jamais reconstituer le mot de passe original.
    En cas de succès, enregistre l'identifiant et le rôle en session.
    """
    try:
        donnees = request.get_json()
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400

        email = donnees.get('email', '').strip()
        mdp   = donnees.get('mot_de_passe', '')

        if not email or not mdp:
            return jsonify({'erreur': 'Email et mot de passe requis'}), 400

        utilisateurs = execute_query(
            "SELECT id_user, nom, mot_de_passe, role FROM Utilisateur WHERE email = %s",
            (email,), fetch=True
        )

        # Message générique pour ne pas indiquer si c'est l'email ou le mot de passe qui est erroné
        if not utilisateurs or not verifier_mot_de_passe(mdp, utilisateurs[0]['mot_de_passe']):
            return jsonify({'erreur': 'Identifiants invalides'}), 401

        utilisateur = utilisateurs[0]
        session['id_user'] = utilisateur['id_user']
        session['role']    = utilisateur['role']

        return jsonify({'message': f'Bienvenue, {utilisateur["nom"]}', 'role': utilisateur['role']}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/deconnexion', methods=['POST'])
@login_requis
def deconnexion():
    """Efface la session et déconnecte l'utilisateur."""
    session.clear()
    return jsonify({'message': 'Déconnexion réussie'}), 200


# =================================================================
# CATALOGUE DE PRODUITS
# =================================================================

@app.route('/produits', methods=['GET'])
def get_produits():
    """
    Retourne la liste des produits actifs avec leurs informations complètes
    (catégorie, marque, fournisseur) en une seule requête via la vue
    vue_produits_complets, évitant des jointures répétées côté Flask.
    Supporte le filtrage par catégorie via paramètre GET optionnel.
    """
    try:
        id_categorie = request.args.get('categorie')

        if id_categorie:
            if not valider_entier_positif(id_categorie):
                return jsonify({'erreur': 'Identifiant de catégorie invalide'}), 400
            produits = execute_query(
                "SELECT * FROM vue_produits_complets WHERE statut = 'actif' AND id_categorie = %s",
                (int(id_categorie),), fetch=True
            )
        else:
            produits = execute_query(
                "SELECT * FROM vue_produits_complets WHERE statut = 'actif'",
                fetch=True
            )

        return jsonify(produits), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/produits/<int:id_produit>', methods=['GET'])
def get_produit(id_produit):
    """
    Retourne le détail d'un produit et son stock disponible.
    Utilise deux vues pour regrouper les informations en deux requêtes
    au lieu de multiples jointures séparées.
    """
    try:
        produits = execute_query(
            "SELECT * FROM vue_produits_complets WHERE id_produit = %s AND statut = 'actif'",
            (id_produit,), fetch=True
        )
        if not produits:
            return jsonify({'erreur': 'Produit introuvable'}), 404

        stock = execute_query(
            "SELECT quantite, entrepot FROM vue_stock_produits WHERE produit = %s",
            (produits[0]['nom'],), fetch=True
        )

        avis = execute_query(
            "SELECT utilisateur, note, commentaire, date_avis FROM vue_avis_produits WHERE produit = %s",
            (produits[0]['nom'],), fetch=True
        )

        return jsonify({'produit': produits[0], 'stock': stock, 'avis': avis}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


# =================================================================
# PANIER
# =================================================================

@app.route('/panier', methods=['GET'])
@login_requis
def get_panier():
    """
    Retourne le contenu du panier de l'utilisateur connecté via la vue
    vue_panier_complet, qui calcule les sous-totaux directement en SQL.
    """
    try:
        id_user = session['id_user']

        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            return jsonify({'panier': [], 'total': 0}), 200

        id_panier = panier[0]['id_panier']
        contenu = execute_query(
            "SELECT produit, quantite, prix, sous_total FROM vue_panier_complet WHERE id_panier = %s",
            (id_panier,), fetch=True
        )

        total = sum(float(item['sous_total']) for item in contenu)
        return jsonify({'panier': contenu, 'total': round(total, 2)}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/panier/ajouter', methods=['POST'])
@login_requis
def ajouter_au_panier():
    """
    Ajoute un produit au panier de l'utilisateur connecté.
    Vérifie d'abord que le stock est suffisant avant d'appeler la
    procédure stockée ajouter_au_panier. Crée le panier si inexistant.
    """
    try:
        donnees = request.get_json()
        id_produit = donnees.get('id_produit')
        quantite   = donnees.get('quantite', 1)
        id_user    = session['id_user']

        # Validation des entrées
        if not valider_entier_positif(id_produit) or not valider_entier_positif(quantite):
            return jsonify({'erreur': 'Identifiant de produit et quantité doivent être des entiers positifs'}), 400

        # Vérification que le produit est actif
        produit = execute_query(
            "SELECT id_produit FROM Produit WHERE id_produit = %s AND statut = 'actif'",
            (id_produit,), fetch=True
        )
        if not produit:
            return jsonify({'erreur': 'Produit introuvable ou inactif'}), 404

        # Vérification du stock disponible avant toute modification
        stock = execute_query(
            "SELECT quantite FROM Stock WHERE id_produit = %s",
            (id_produit,), fetch=True
        )
        if not stock or stock[0]['quantite'] < int(quantite):
            return jsonify({'erreur': 'Stock insuffisant'}), 409

        # Récupération ou création du panier de l'utilisateur
        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            id_panier = execute_query(
                "INSERT INTO Panier (id_user) VALUES (%s)",
                (id_user,)
            )
        else:
            id_panier = panier[0]['id_panier']

        # Appel de la procédure stockée (gère ON DUPLICATE KEY UPDATE)
        call_procedure('ajouter_au_panier', (id_panier, int(id_produit), int(quantite)))
        return jsonify({'message': 'Produit ajouté au panier'}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/panier/retirer', methods=['DELETE'])
@login_requis
def retirer_du_panier():
    """
    Retire un produit du panier de l'utilisateur connecté.
    Vérifie que le panier appartient bien à l'utilisateur en session
    avant toute suppression.
    """
    try:
        donnees = request.get_json()
        id_produit = donnees.get('id_produit')
        id_user    = session['id_user']

        if not valider_entier_positif(id_produit):
            return jsonify({'erreur': 'Identifiant de produit invalide'}), 400

        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            return jsonify({'erreur': 'Panier introuvable'}), 404

        execute_query(
            "DELETE FROM Panier_Produit WHERE id_panier = %s AND id_produit = %s",
            (panier[0]['id_panier'], int(id_produit))
        )
        return jsonify({'message': 'Produit retiré du panier'}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


# =================================================================
# COMMANDES
# =================================================================

@app.route('/commande', methods=['POST'])
@login_requis
def passer_commande():
    """
    Crée une commande à partir du panier de l'utilisateur connecté.

    Logique d'affaire :
    1. Vérification que le panier n'est pas vide
    2. Validation du stock pour chaque article avant toute modification
    3. Appel de la procédure creer_commande (calcule le total)
    4. Mise à jour du stock pour chaque produit commandé
    5. Vidage du panier après confirmation

    Toutes ces étapes sont dans un try-except pour éviter un état
    incohérent en cas d'erreur partielle.
    """
    try:
        donnees    = request.get_json()
        id_user    = session['id_user']
        id_livraison = donnees.get('id_livraison')

        if not valider_entier_positif(id_livraison):
            return jsonify({'erreur': 'Mode de livraison invalide'}), 400

        # Vérification que le mode de livraison existe
        livraison = execute_query(
            "SELECT id_livraison FROM Livraison WHERE id_livraison = %s",
            (id_livraison,), fetch=True
        )
        if not livraison:
            return jsonify({'erreur': 'Mode de livraison introuvable'}), 404

        # Récupération du panier avec les quantités
        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            return jsonify({'erreur': 'Panier vide ou introuvable'}), 400

        id_panier = panier[0]['id_panier']
        articles = execute_query(
            "SELECT id_produit, quantite FROM Panier_Produit WHERE id_panier = %s",
            (id_panier,), fetch=True
        )
        if not articles:
            return jsonify({'erreur': 'Le panier est vide'}), 400

        # Vérification du stock pour TOUS les articles avant toute modification
        # Si un seul article manque de stock, on rejette toute la commande
        for article in articles:
            stock = execute_query(
                "SELECT quantite FROM Stock WHERE id_produit = %s",
                (article['id_produit'],), fetch=True
            )
            if not stock or stock[0]['quantite'] < article['quantite']:
                return jsonify({'erreur': f'Stock insuffisant pour le produit {article["id_produit"]}'}), 409

        # Création de la commande via la procédure stockée
        call_procedure('creer_commande', (id_user, int(id_livraison)))

        # Mise à jour du stock pour chaque produit commandé
        for article in articles:
            call_procedure('mettre_a_jour_stock', (article['id_produit'], article['quantite']))

        # Vidage du panier après confirmation de la commande
        execute_query(
            "DELETE FROM Panier_Produit WHERE id_panier = %s",
            (id_panier,)
        )

        return jsonify({'message': 'Commande passée avec succès'}), 201

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/commandes', methods=['GET'])
@login_requis
def get_commandes_utilisateur():
    try:
        id_user = session['id_user']
        commandes = execute_query(
            """SELECT id_commande, total, statut, date_commande, type_livraison
               FROM vue_commandes_details
               WHERE id_commande IN (
                   SELECT id_commande FROM Commande WHERE id_user = %s
               )""",
            (id_user,), fetch=True
        )
        return jsonify(commandes), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500

# =================================================================
# AVIS
# =================================================================

@app.route('/avis', methods=['POST'])
@login_requis
def ajouter_avis():
    """
    Permet à un client connecté de soumettre un avis sur un produit.
    Valide que la note est un entier entre 1 et 5 côté serveur,
    en complément de la contrainte CHECK définie dans le schéma SQL.
    """
    try:
        donnees    = request.get_json()
        id_produit = donnees.get('id_produit')
        note       = donnees.get('note')
        commentaire = donnees.get('commentaire', '').strip()
        id_user    = session['id_user']

        if not valider_entier_positif(id_produit):
            return jsonify({'erreur': 'Identifiant de produit invalide'}), 400
        try:
            note = int(note)
            if not (1 <= note <= 5):
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'La note doit être un entier entre 1 et 5'}), 400

        execute_query(
            "INSERT INTO Avis (id_user, id_produit, note, commentaire) VALUES (%s, %s, %s, %s)",
            (id_user, int(id_produit), note, commentaire)
        )
        return jsonify({'message': 'Avis ajouté avec succès'}), 201

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


# =================================================================
# RETOURS
# =================================================================

@app.route('/retour', methods=['POST'])
@login_requis
def demander_retour():
    """
    Permet à un client de demander un retour sur une de ses commandes.
    Vérifie que la commande appartient bien à l'utilisateur connecté
    avant d'insérer la demande de retour.
    """
    try:
        donnees     = request.get_json()
        id_commande = donnees.get('id_commande')
        raison      = donnees.get('raison', '').strip()
        id_user     = session['id_user']

        if not valider_entier_positif(id_commande):
            return jsonify({'erreur': 'Identifiant de commande invalide'}), 400
        if not raison:
            return jsonify({'erreur': 'Une raison de retour est requise'}), 400

        # Vérification que la commande appartient à l'utilisateur connecté
        commande = execute_query(
            "SELECT id_commande FROM Commande WHERE id_commande = %s AND id_user = %s",
            (int(id_commande), id_user), fetch=True
        )
        if not commande:
            return jsonify({'erreur': 'Commande introuvable ou non autorisée'}), 403

        execute_query(
            "INSERT INTO Retour (id_commande, raison) VALUES (%s, %s)",
            (int(id_commande), raison)
        )
        return jsonify({'message': 'Demande de retour soumise'}), 201

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


# =================================================================
# ADMINISTRATION (rôle admin requis)
# =================================================================

@app.route('/admin/produit', methods=['POST'])
@admin_requis
def ajouter_produit():
    """
    Permet à un administrateur d'ajouter un nouveau produit au catalogue
    via la procédure stockée ajouter_produit.
    Valide que le prix est un nombre positif et que les clés étrangères
    (catégorie, fournisseur, marque) sont des entiers valides.
    """
    try:
        donnees = request.get_json()

        nom           = donnees.get('nom', '').strip()
        description   = donnees.get('description', '').strip()
        prix          = donnees.get('prix')
        couleur       = donnees.get('couleur', '').strip()
        genre         = donnees.get('genre', '').strip()
        type_produit  = donnees.get('type', '').strip()
        id_categorie  = donnees.get('id_categorie')
        id_fournisseur = donnees.get('id_fournisseur')
        id_marque     = donnees.get('id_marque')

        if not nom:
            return jsonify({'erreur': 'Le nom du produit est requis'}), 400
        try:
            prix = float(prix)
            if prix <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'Le prix doit être un nombre positif'}), 400
        for champ, valeur in [('id_categorie', id_categorie),
                               ('id_fournisseur', id_fournisseur),
                               ('id_marque', id_marque)]:
            if not valider_entier_positif(valeur):
                return jsonify({'erreur': f'{champ} invalide'}), 400

        call_procedure('ajouter_produit', (
            nom, description, prix, couleur, genre, type_produit,
            int(id_categorie), int(id_fournisseur), int(id_marque)
        ))
        return jsonify({'message': 'Produit ajouté avec succès'}), 201

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/admin/commandes', methods=['GET'])
@admin_requis
def get_toutes_commandes():
    """
    Retourne toutes les commandes du système via la vue vue_commandes_details.
    Réservé aux administrateurs.
    """
    try:
        commandes = execute_query(
            "SELECT * FROM vue_commandes_details ORDER BY date_commande DESC",
            fetch=True
        )
        return jsonify(commandes), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500
    
@app.route('/categories', methods=['GET'])
def get_categories():
    try:
        categories = execute_query("SELECT * FROM Categorie", fetch=True)
        return jsonify(categories), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500

@app.route('/marques', methods=['GET'])
def get_marques():
    try:
        marques = execute_query("SELECT * FROM Marque", fetch=True)
        return jsonify(marques), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500

@app.route('/fournisseurs', methods=['GET'])
def get_fournisseurs():
    try:
        fournisseurs = execute_query("SELECT * FROM Fournisseur", fetch=True)
        return jsonify(fournisseurs), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500

@app.route('/livraisons', methods=['GET'])
def get_livraisons():
    try:
        livraisons = execute_query("SELECT * FROM Livraison", fetch=True)
        return jsonify(livraisons), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500

@app.route('/admin/stocks', methods=['GET'])
@admin_requis
def get_stocks():
    try:
        stocks = execute_query(
            "SELECT s.id_produit, p.nom AS produit, s.quantite, s.entrepot FROM Stock s JOIN Produit p ON s.id_produit = p.id_produit",
            fetch=True
        )
        return jsonify(stocks), 200
    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/admin/commande/<int:id_commande>/statut', methods=['PUT'])
@admin_requis
def mettre_a_jour_statut(id_commande):
    """
    Permet à un administrateur de mettre à jour le statut d'une commande.
    Valide que le statut fourni correspond à une valeur autorisée par
    le ENUM défini dans le schéma SQL.
    """
    try:
        donnees = request.get_json()
        statut  = donnees.get('statut', '').strip()

        statuts_valides = {'en_attente', 'payee', 'expediee', 'livree', 'annulee'}
        if statut not in statuts_valides:
            return jsonify({'erreur': f'Statut invalide. Valeurs acceptées : {statuts_valides}'}), 400

        execute_query(
            "UPDATE Commande SET statut = %s WHERE id_commande = %s",
            (statut, id_commande)
        )
        return jsonify({'message': 'Statut mis à jour'}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


@app.route('/admin/stock/<int:id_produit>', methods=['PUT'])
@admin_requis
def mettre_a_jour_stock_admin(id_produit):
    """
    Permet à un administrateur de mettre à jour directement la quantité
    en stock d'un produit (réapprovisionnement).
    """
    try:
        donnees  = request.get_json()
        quantite = donnees.get('quantite')

        try:
            quantite = int(quantite)
            if quantite < 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'La quantité doit être un entier positif ou nul'}), 400

        execute_query(
            "UPDATE Stock SET quantite = %s WHERE id_produit = %s",
            (quantite, id_produit)
        )
        return jsonify({'message': 'Stock mis à jour'}), 200

    except Exception as e:
        return jsonify({'erreur': str(e)}), 500


# =================================================================
# POINT D'ENTRÉE
# =================================================================

if __name__ == '__main__':
    app.run(debug=True)