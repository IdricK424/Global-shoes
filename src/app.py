import os
from flask import Flask, request, jsonify, session, render_template, redirect
from flask_bcrypt import Bcrypt
from datetime import datetime, timedelta
from db import execute_query, call_procedure
from auth import (
    bcrypt, login_requis, admin_requis,
    valider_email, valider_mot_de_passe, valider_entier_positif,
    hacher_mot_de_passe, verifier_mot_de_passe
)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'cle_secrete_a_changer_en_production')
bcrypt.init_app(app)

# =================================================================
# ROUTES HTML — servent les pages au navigateur
# =================================================================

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

@app.route('/page/admin', methods=['GET'])
def page_admin():
    if 'id_user' not in session:
        return redirect('/page/connexion')
    if session.get('role') != 'admin':
        return redirect('/page/catalogue')
    return render_template('admin.html')

# =================================================================
# ROUTES API — préfixe /api/ pour éviter les conflits avec les pages HTML
# =================================================================

@app.route('/api/produits', methods=['GET'])
def api_get_produits():
    """
    Route API catalogue. Accepte les paramètres 'categorie' et 'genre'
    pour filtrer les produits actifs.
    """
    try:
        id_categorie = request.args.get('categorie')
        genre        = request.args.get('genre', '').strip()

        # Construction de la requête sans f-string : seules les valeurs
        # utilisateur passent via des paramètres %s (jamais dans la requête elle-même)
        query  = "SELECT * FROM vue_produits_complets WHERE statut = 'actif'"
        params = []

        if id_categorie:
            if not valider_entier_positif(id_categorie):
                return jsonify({'erreur': 'Identifiant de catégorie invalide'}), 400
            query += " AND id_categorie = %s"
            params.append(int(id_categorie))

        if genre:
            query += " AND genre = %s"
            params.append(genre)

        produits = execute_query(query, tuple(params), fetch=True)
        return jsonify(produits), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/api/produits/<int:id_produit>', methods=['GET'])
def api_get_produit(id_produit):
    """Route API pour le détail d'un produit."""
    return get_produit(id_produit)


@app.route('/api/panier', methods=['GET'])
@login_requis
def api_get_panier():
    """Route API pour le contenu du panier."""
    return get_panier()


@app.route('/api/commandes', methods=['GET'])
@login_requis
def api_get_commandes():
    """Route API pour l'historique des commandes."""
    return get_commandes_utilisateur()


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
        donnees = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400

        nom     = donnees.get('nom', '').strip()
        prenom  = donnees.get('prenom', '').strip()
        email   = donnees.get('email', '').strip()
        adresse = donnees.get('adresse', '').strip()
        mdp     = donnees.get('mot_de_passe', '')

        if not all([nom, prenom, email, mdp]):
            return jsonify({'erreur': 'Tous les champs obligatoires doivent être remplis'}), 400
        if not valider_email(email):
            return jsonify({'erreur': "Format d'email invalide"}), 400
        if not valider_mot_de_passe(mdp):
            return jsonify({'erreur': 'Le mot de passe doit contenir au moins 8 caractères'}), 400

        existant = execute_query(
            "SELECT id_user FROM Utilisateur WHERE email = %s",
            (email,), fetch=True
        )
        if existant:
            return jsonify({'erreur': 'Cet email est déjà utilisé'}), 409

        hash_mdp = hacher_mot_de_passe(mdp)
        execute_query(
            "INSERT INTO Utilisateur (nom, prenom, email, adresse, mot_de_passe) VALUES (%s, %s, %s, %s, %s)",
            (nom, prenom, email, adresse, hash_mdp)
        )
        return jsonify({'message': 'Inscription réussie'}), 201

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/connexion', methods=['POST'])
def connexion():
    """
    Connexion d'un utilisateur existant.
    Compare le mot de passe soumis au hachage bcrypt stocké en base,
    sans jamais reconstituer le mot de passe original.
    Message d'erreur générique pour ne pas révéler lequel des deux champs est erroné.
    """
    try:
        donnees = request.get_json(force=True, silent=True)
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

        if not utilisateurs or not verifier_mot_de_passe(mdp, utilisateurs[0]['mot_de_passe']):
            return jsonify({'erreur': 'Identifiants invalides'}), 401

        utilisateur = utilisateurs[0]
        session['id_user'] = utilisateur['id_user']
        session['role']    = utilisateur['role']

        return jsonify({'message': f'Bienvenue, {utilisateur["nom"]}', 'role': utilisateur['role']}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/api/session', methods=['GET'])
def api_session():
    """Retourne les informations de la session courante (rôle, id_user)."""
    if 'id_user' not in session:
        return jsonify({'connecte': False}), 200
    return jsonify({'connecte': True, 'role': session.get('role')}), 200


@app.route('/deconnexion', methods=['POST'])
@login_requis
def deconnexion():
    """Efface la session et déconnecte l'utilisateur."""
    session.clear()
    return jsonify({'message': 'Déconnexion réussie'}), 200


# =================================================================
# CATALOGUE DE PRODUITS
# =================================================================

@app.route('/produits/<int:id_produit>', methods=['GET'])
def get_produit(id_produit):
    """
    Retourne le détail d'un produit, son stock et ses avis.
    Utilise les vues SQL pour minimiser les jointures côté Flask.
    """
    try:
        produits = execute_query(
            "SELECT * FROM vue_produits_complets WHERE id_produit = %s AND statut = 'actif'",
            (id_produit,), fetch=True
        )
        if not produits:
            return jsonify({'erreur': 'Produit introuvable'}), 404

        stock = execute_query(
            "SELECT quantite, entrepot FROM vue_stock_produits WHERE id_produit = %s",
            (id_produit,), fetch=True
        )
        avis = execute_query(
            "SELECT utilisateur, note, commentaire, date_avis FROM vue_avis_produits WHERE id_produit = %s",
            (id_produit,), fetch=True
        )
        return jsonify({'produit': produits[0], 'stock': stock, 'avis': avis}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# PANIER
# =================================================================

@app.route('/panier', methods=['GET'])
@login_requis
def get_panier():
    """
    Retourne le contenu du panier avec id_produit inclus pour permettre
    la modification de quantité et le retrait depuis le frontend.
    Utilise la vue vue_panier_complet qui calcule les sous-totaux en SQL.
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
            """SELECT vpc.id_produit, vpc.produit, vpc.quantite, vpc.prix, vpc.sous_total,
                      COALESCE(s.quantite, 0) AS stock_disponible
               FROM vue_panier_complet vpc
               LEFT JOIN Stock s ON s.id_produit = vpc.id_produit
               WHERE vpc.id_panier = %s""",
            (id_panier,), fetch=True
        )

        total = sum(float(item['sous_total']) for item in contenu)
        return jsonify({'panier': contenu, 'total': round(total, 2)}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/panier/ajouter', methods=['POST'])
@login_requis
def ajouter_au_panier():
    """
    Ajoute un produit au panier après vérification du stock.
    Crée le panier si l'utilisateur n'en a pas encore.
    Utilise la procédure ajouter_au_panier (ON DUPLICATE KEY UPDATE).
    """
    try:
        donnees    = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_produit = donnees.get('id_produit')
        quantite   = donnees.get('quantite', 1)
        id_user    = session['id_user']

        if not valider_entier_positif(id_produit) or not valider_entier_positif(quantite):
            return jsonify({'erreur': 'Identifiant de produit et quantité doivent être des entiers positifs'}), 400

        produit = execute_query(
            "SELECT id_produit FROM Produit WHERE id_produit = %s AND statut = 'actif'",
            (id_produit,), fetch=True
        )
        if not produit:
            return jsonify({'erreur': 'Produit introuvable ou inactif'}), 404

        stock = execute_query(
            "SELECT quantite FROM Stock WHERE id_produit = %s",
            (id_produit,), fetch=True
        )
        if not stock or stock[0]['quantite'] < int(quantite):
            return jsonify({'erreur': 'Stock insuffisant'}), 409

        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            id_panier = execute_query(
                "INSERT INTO Panier (id_user) VALUES (%s)", (id_user,)
            )
        else:
            id_panier = panier[0]['id_panier']

        call_procedure('ajouter_au_panier', (id_panier, int(id_produit), int(quantite)))
        return jsonify({'message': 'Produit ajouté au panier'}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/panier/modifier', methods=['PUT'])
@login_requis
def modifier_quantite_panier():
    """
    Modifie la quantité d'un article dans le panier.
    Accepte une nouvelle_quantite absolue (pas un delta).
    Si nouvelle_quantite <= 0, l'article est retiré du panier.
    Utilise la procédure modifier_quantite_panier.
    Vérifie que le stock est suffisant avant toute modification.
    """
    try:
        donnees           = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_produit        = donnees.get('id_produit')
        nouvelle_quantite = donnees.get('nouvelle_quantite')
        id_user           = session['id_user']

        # Validation de l'identifiant produit
        if not valider_entier_positif(id_produit):
            return jsonify({'erreur': 'Identifiant de produit invalide'}), 400

        # Validation de la nouvelle quantité (entier >= 0)
        try:
            nouvelle_quantite = int(nouvelle_quantite)
            if nouvelle_quantite < 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'La quantité doit être un entier positif ou nul'}), 400

        # Récupération du panier de l'utilisateur
        panier = execute_query(
            "SELECT id_panier FROM Panier WHERE id_user = %s",
            (id_user,), fetch=True
        )
        if not panier:
            return jsonify({'erreur': 'Panier introuvable'}), 404

        id_panier = panier[0]['id_panier']

        # Si quantité > 0, vérifier que le stock est suffisant
        if nouvelle_quantite > 0:
            stock = execute_query(
                "SELECT quantite FROM Stock WHERE id_produit = %s",
                (int(id_produit),), fetch=True
            )
            if not stock or stock[0]['quantite'] < nouvelle_quantite:
                return jsonify({'erreur': 'Stock insuffisant'}), 409

        # Appel de la procédure qui gère la mise à jour ou suppression
        call_procedure('modifier_quantite_panier', (id_panier, int(id_produit), nouvelle_quantite))
        return jsonify({'message': 'Quantité mise à jour'}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/panier/retirer', methods=['DELETE'])
@login_requis
def retirer_du_panier():
    """
    Retire complètement un produit du panier.
    Vérifie que le panier appartient à l'utilisateur connecté.
    """
    try:
        donnees    = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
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
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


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
    2. Validation du stock pour TOUS les articles avant toute modification
    3. Appel de la procédure creer_commande (calcule le total)
    4. Mise à jour du stock via mettre_a_jour_stock pour chaque article
    5. Vidage du panier après confirmation

    Tout est dans un try-except pour éviter un état incohérent.
    """
    try:
        donnees      = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_user      = session['id_user']
        id_livraison = donnees.get('id_livraison')

        if not valider_entier_positif(id_livraison):
            return jsonify({'erreur': 'Mode de livraison invalide'}), 400

        livraison = execute_query(
            "SELECT id_livraison FROM Livraison WHERE id_livraison = %s",
            (id_livraison,), fetch=True
        )
        if not livraison:
            return jsonify({'erreur': 'Mode de livraison introuvable'}), 404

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

        # Vérification du stock pour tous les articles avant toute modification
        for article in articles:
            stock = execute_query(
                "SELECT quantite FROM Stock WHERE id_produit = %s",
                (article['id_produit'],), fetch=True
            )
            if not stock or stock[0]['quantite'] < article['quantite']:
                return jsonify({'erreur': f'Stock insuffisant pour le produit {article["id_produit"]}'}), 409

        call_procedure('creer_commande', (id_user, int(id_livraison)))

        for article in articles:
            call_procedure('mettre_a_jour_stock', (article['id_produit'], article['quantite']))

        execute_query(
            "DELETE FROM Panier_Produit WHERE id_panier = %s", (id_panier,)
        )
        return jsonify({'message': 'Commande passée avec succès'}), 201

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/commandes', methods=['GET'])
@login_requis
def get_commandes_utilisateur():
    """Retourne l'historique des commandes de l'utilisateur connecté."""
    try:
        id_user = session['id_user']
        commandes = execute_query(
            """SELECT id_commande, total, statut, date_commande, type_livraison
               FROM vue_commandes_details
               WHERE id_commande IN (
                   SELECT id_commande FROM Commande WHERE id_user = %s
               )
               ORDER BY date_commande DESC""",
            (id_user,), fetch=True
        )
        return jsonify(commandes), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/commande/<int:id_commande>/annuler', methods=['PUT'])
@login_requis
def annuler_commande(id_commande):
    """
    Permet à un client d'annuler une commande dans les 3 minutes suivant
    sa création. La commande doit être au statut 'en_attente'.
    """
    try:
        id_user = session['id_user']

        commande = execute_query(
            "SELECT id_commande, statut, date_commande FROM Commande WHERE id_commande = %s AND id_user = %s",
            (id_commande, id_user), fetch=True
        )
        if not commande:
            return jsonify({'erreur': 'Commande introuvable'}), 404

        c = commande[0]
        if c['statut'] != 'en_attente':
            return jsonify({'erreur': 'Seules les commandes en attente peuvent être annulées'}), 400

        if datetime.now() - c['date_commande'] > timedelta(minutes=3):
            return jsonify({'erreur': "Le délai d'annulation de 3 minutes est dépassé"}), 400

        execute_query(
            "UPDATE Commande SET statut = 'annulee' WHERE id_commande = %s",
            (id_commande,)
        )
        return jsonify({'message': 'Commande annulée avec succès'}), 200

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# AVIS
# =================================================================

@app.route('/avis', methods=['POST'])
@login_requis
def ajouter_avis():
    """
    Soumet un avis sur un produit.
    Valide la note entre 1 et 5 côté serveur, en complément
    de la contrainte CHECK dans le schéma SQL.
    """
    try:
        donnees     = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_produit  = donnees.get('id_produit')
        note        = donnees.get('note')
        commentaire = donnees.get('commentaire', '').strip()
        id_user     = session['id_user']

        if not valider_entier_positif(id_produit):
            return jsonify({'erreur': 'Identifiant de produit invalide'}), 400
        try:
            note = int(note)
            if not (1 <= note <= 5):
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'La note doit être un entier entre 1 et 5'}), 400
        if not commentaire:
            return jsonify({'erreur': 'Un commentaire est requis'}), 400

        execute_query(
            "INSERT INTO Avis (id_user, id_produit, note, commentaire) VALUES (%s, %s, %s, %s)",
            (id_user, int(id_produit), note, commentaire)
        )
        return jsonify({'message': 'Avis ajouté avec succès'}), 201

    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# RETOURS
# =================================================================

@app.route('/retour', methods=['POST'])
@login_requis
def demander_retour():
    """
    Demande un retour sur une commande.
    Vérifie que la commande appartient à l'utilisateur connecté.
    """
    try:
        donnees     = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_commande = donnees.get('id_commande')
        raison      = donnees.get('raison', '').strip()
        id_user     = session['id_user']

        if not valider_entier_positif(id_commande):
            return jsonify({'erreur': 'Identifiant de commande invalide'}), 400
        if not raison:
            return jsonify({'erreur': 'Une raison de retour est requise'}), 400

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
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# LISTES DE RÉFÉRENCE
# =================================================================

@app.route('/categories', methods=['GET'])
def get_categories():
    try:
        return jsonify(execute_query("SELECT * FROM Categorie ORDER BY nom", fetch=True)), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/marques', methods=['GET'])
def get_marques():
    try:
        return jsonify(execute_query("SELECT * FROM Marque ORDER BY nom", fetch=True)), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/fournisseurs', methods=['GET'])
def get_fournisseurs():
    try:
        return jsonify(execute_query("SELECT * FROM Fournisseur ORDER BY nom", fetch=True)), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/livraisons', methods=['GET'])
def get_livraisons():
    try:
        return jsonify(execute_query("SELECT * FROM Livraison ORDER BY prix", fetch=True)), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# ADMINISTRATION (rôle admin requis)
# =================================================================

@app.route('/admin/produit', methods=['POST'])
@admin_requis
def ajouter_produit():
    """
    Ajoute un produit via la procédure stockée ajouter_produit.
    Valide le prix et les clés étrangères avant l'appel.
    """
    try:
        donnees        = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        nom            = donnees.get('nom', '').strip()
        description    = donnees.get('description', '').strip()
        prix           = donnees.get('prix')
        couleur        = donnees.get('couleur', '').strip()
        genre          = donnees.get('genre', '').strip()
        type_produit   = donnees.get('type', '').strip()
        id_categorie   = donnees.get('id_categorie')
        id_fournisseur = donnees.get('id_fournisseur')
        id_marque      = donnees.get('id_marque')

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
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/commandes', methods=['GET'])
@admin_requis
def get_toutes_commandes():
    """Retourne toutes les commandes pour l'administration."""
    try:
        commandes = execute_query(
            "SELECT * FROM vue_commandes_details ORDER BY date_commande DESC",
            fetch=True
        )
        return jsonify(commandes), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/commande/<int:id_commande>/statut', methods=['PUT'])
@admin_requis
def mettre_a_jour_statut(id_commande):
    """
    Met à jour le statut d'une commande.
    Valide que la valeur correspond au ENUM du schéma SQL.
    """
    try:
        donnees = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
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
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/stocks', methods=['GET'])
@admin_requis
def get_stocks():
    """Retourne le stock de tous les produits."""
    try:
        stocks = execute_query(
            """SELECT s.id_produit, p.nom AS produit, s.quantite, s.entrepot
               FROM Stock s JOIN Produit p ON s.id_produit = p.id_produit
               ORDER BY p.nom""",
            fetch=True
        )
        return jsonify(stocks), 200
    except Exception as e:
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/stock/<int:id_produit>', methods=['PUT'])
@admin_requis
def mettre_a_jour_stock_admin(id_produit):
    """Met à jour la quantité en stock d'un produit (réapprovisionnement)."""
    try:
        donnees  = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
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
        app.logger.error(f'Erreur : {e}'); return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/statistiques', methods=['GET'])
@admin_requis
def get_statistiques():
    """
    Retourne des statistiques agrégées sur les commandes par statut.
    Utilise GROUP BY + COUNT + SUM pour produire un résumé en une seule requête.
    """
    try:
        stats = execute_query(
            """SELECT statut,
                      COUNT(*)       AS nb_commandes,
                      SUM(total)     AS revenus_total,
                      AVG(total)     AS panier_moyen,
                      MIN(total)     AS commande_min,
                      MAX(total)     AS commande_max
               FROM Commande
               GROUP BY statut
               ORDER BY nb_commandes DESC""",
            fetch=True
        )
        return jsonify(stats), 200
    except Exception as e:
        app.logger.error(f"Erreur statistiques : {e}")
        return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/promotion', methods=['POST'])
@admin_requis
def appliquer_promotion():
    """
    Applique une réduction en pourcentage sur tous les produits actifs
    d'une catégorie donnée via la procédure stockée appliquer_promotion_categorie.
    """
    try:
        donnees      = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        id_categorie = donnees.get('id_categorie')
        pourcentage  = donnees.get('pourcentage')

        if not valider_entier_positif(id_categorie):
            return jsonify({'erreur': 'id_categorie invalide'}), 400
        try:
            pourcentage = float(pourcentage)
            if pourcentage <= 0 or pourcentage >= 100:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'Le pourcentage doit être entre 1 et 99'}), 400

        call_procedure('appliquer_promotion_categorie', (int(id_categorie), pourcentage))
        return jsonify({'message': f'Promotion de {pourcentage}% appliquée à la catégorie {id_categorie}'}), 200

    except Exception as e:
        app.logger.error(f"Erreur promotion : {e}")
        return jsonify({'erreur': 'Erreur interne du serveur'}), 500


@app.route('/admin/reapprovisionner', methods=['POST'])
@admin_requis
def reapprovisionner():
    """
    Réapprovisionne tous les stocks sous un seuil donné
    via la procédure stockée reapprovisionner_stock.
    """
    try:
        donnees        = request.get_json(force=True, silent=True)
        if not donnees:
            return jsonify({'erreur': 'Données manquantes'}), 400
        seuil          = donnees.get('seuil')
        quantite_ajout = donnees.get('quantite_ajout')

        try:
            seuil          = int(seuil)
            quantite_ajout = int(quantite_ajout)
            if seuil < 0 or quantite_ajout <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({'erreur': 'Seuil et quantité d\'ajout doivent être des entiers positifs'}), 400

        call_procedure('reapprovisionner_stock', (seuil, quantite_ajout))
        return jsonify({'message': f'Stocks sous {seuil} unités réapprovisionnés de {quantite_ajout} unités'}), 200

    except Exception as e:
        app.logger.error(f"Erreur réapprovisionnement : {e}")
        return jsonify({'erreur': 'Erreur interne du serveur'}), 500


# =================================================================
# POINT D'ENTRÉE
# =================================================================

if __name__ == '__main__':
    app.run(debug=True)