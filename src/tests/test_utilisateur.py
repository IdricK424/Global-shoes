"""
Tests des routes utilisateur de Global-shoes.

Couvre : inscription, connexion, panier (GET/ajouter/modifier/retirer),
         commande (créer/annuler), avis, retour.
La base de données est entièrement mockée via unittest.mock.patch.
"""
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta


# ===========================================================================
# INSCRIPTION
# ===========================================================================

class TestInscription:
    """POST /inscription"""

    PAYLOAD_VALIDE = {
        'nom': 'Tremblay', 'prenom': 'Isaac',
        'email': 'isaac@example.com',
        'adresse': '123 Rue Laval',
        'mot_de_passe': 'motdepasse123'
    }

    def test_inscription_valide_retourne_201(self, client):
        with patch('app.execute_query', side_effect=[[], None]):
            res = client.post('/inscription', json=self.PAYLOAD_VALIDE)
        assert res.status_code == 201

    def test_email_deja_utilise_retourne_409(self, client):
        utilisateur_existant = [{'id_user': 1}]
        with patch('app.execute_query', return_value=utilisateur_existant):
            res = client.post('/inscription', json=self.PAYLOAD_VALIDE)
        assert res.status_code == 409

    def test_email_invalide_retourne_400(self, client):
        payload = {**self.PAYLOAD_VALIDE, 'email': 'pas-un-email'}
        res = client.post('/inscription', json=payload)
        assert res.status_code == 400

    def test_mot_de_passe_trop_court_retourne_400(self, client):
        payload = {**self.PAYLOAD_VALIDE, 'mot_de_passe': 'abc'}
        res = client.post('/inscription', json=payload)
        assert res.status_code == 400

    # adresse est optionnelle dans le schéma — seuls nom, prenom, email, mot_de_passe sont obligatoires
    @pytest.mark.parametrize('champ', ['nom', 'prenom', 'email', 'mot_de_passe'])
    def test_champ_obligatoire_manquant_retourne_400(self, client, champ):
        payload = {k: v for k, v in self.PAYLOAD_VALIDE.items() if k != champ}
        with patch('app.execute_query', return_value=[]):
            res = client.post('/inscription', json=payload)
        assert res.status_code == 400

    def test_json_absent_retourne_400(self, client):
        # get_json(force=True, silent=True) retourne None → 400
        res = client.post('/inscription', data='pas du json',
                          content_type='text/plain')
        assert res.status_code == 400


# ===========================================================================
# CONNEXION
# ===========================================================================

class TestConnexion:
    """POST /connexion"""

    def _utilisateur(self, role='client'):
        from flask_bcrypt import Bcrypt
        from flask import Flask
        _app = Flask(__name__)
        b = Bcrypt(_app)
        with _app.app_context():
            hash_mdp = b.generate_password_hash('motdepasse123').decode()
        return [{'id_user': 2, 'nom': 'Dupont', 'mot_de_passe': hash_mdp, 'role': role}]

    def test_identifiants_valides_retourne_200(self, client):
        with patch('app.execute_query', return_value=self._utilisateur()):
            res = client.post('/connexion',
                              json={'email': 'test@example.com', 'mot_de_passe': 'motdepasse123'})
        assert res.status_code == 200
        assert res.get_json()['role'] == 'client'

    def test_admin_retourne_role_admin(self, client):
        with patch('app.execute_query', return_value=self._utilisateur(role='admin')):
            res = client.post('/connexion',
                              json={'email': 'admin@admin.com', 'mot_de_passe': 'motdepasse123'})
        assert res.status_code == 200
        assert res.get_json()['role'] == 'admin'

    def test_mauvais_mot_de_passe_retourne_401(self, client):
        with patch('app.execute_query', return_value=self._utilisateur()):
            res = client.post('/connexion',
                              json={'email': 'test@example.com', 'mot_de_passe': 'mauvais'})
        assert res.status_code == 401

    def test_email_inexistant_retourne_401(self, client):
        with patch('app.execute_query', return_value=[]):
            res = client.post('/connexion',
                              json={'email': 'inconnu@example.com', 'mot_de_passe': 'motdepasse123'})
        assert res.status_code == 401

    def test_champs_manquants_retourne_400(self, client):
        res = client.post('/connexion', json={'email': 'test@example.com'})
        assert res.status_code == 400

    def test_json_absent_retourne_400(self, client):
        # get_json(force=True, silent=True) retourne None → 400
        res = client.post('/connexion', data='pas du json', content_type='text/plain')
        assert res.status_code == 400

    def test_non_connecte_deconnexion_retourne_401(self, client):
        res = client.post('/deconnexion')
        assert res.status_code == 401


# ===========================================================================
# PANIER
# ===========================================================================

class TestPanier:
    """GET /panier  |  POST /panier/ajouter  |  PUT /panier/modifier  |  DELETE /panier/retirer"""

    def test_get_panier_non_connecte_retourne_401(self, client):
        res = client.get('/panier')
        assert res.status_code == 401

    def test_get_panier_vide_retourne_200(self, user_client):
        with patch('app.execute_query', return_value=[]):
            res = user_client.get('/panier')
        assert res.status_code == 200
        donnees = res.get_json()
        assert donnees['panier'] == []
        assert donnees['total'] == 0

    def test_get_panier_avec_articles_retourne_200(self, user_client):
        panier_db = [{'id_panier': 5}]
        contenu_db = [{'id_produit': 1, 'produit': 'Runner Pro',
                        'quantite': 2, 'prix': '89.99',
                        'sous_total': '179.98', 'stock_disponible': 10}]
        with patch('app.execute_query', side_effect=[panier_db, contenu_db]):
            res = user_client.get('/panier')
        assert res.status_code == 200
        assert len(res.get_json()['panier']) == 1

    def test_ajouter_produit_valide_retourne_200(self, user_client):
        produit_db   = [{'id_produit': 1}]
        stock_db     = [{'quantite': 10}]
        panier_db    = [{'id_panier': 5}]
        with patch('app.execute_query', side_effect=[produit_db, stock_db, panier_db]):
            with patch('app.call_procedure', return_value=None):
                res = user_client.post('/panier/ajouter',
                                       json={'id_produit': 1, 'quantite': 2})
        assert res.status_code == 200

    def test_ajouter_stock_insuffisant_retourne_409(self, user_client):
        produit_db = [{'id_produit': 1}]
        stock_db   = [{'quantite': 1}]
        with patch('app.execute_query', side_effect=[produit_db, stock_db]):
            res = user_client.post('/panier/ajouter',
                                   json={'id_produit': 1, 'quantite': 5})
        assert res.status_code == 409

    def test_ajouter_produit_inexistant_retourne_404(self, user_client):
        with patch('app.execute_query', return_value=[]):
            res = user_client.post('/panier/ajouter',
                                   json={'id_produit': 999, 'quantite': 1})
        assert res.status_code == 404

    @pytest.mark.parametrize('payload', [
        {'id_produit': 0, 'quantite': 1},
        {'id_produit': -1, 'quantite': 1},
        {'id_produit': 1, 'quantite': 0},
        {'id_produit': 'abc', 'quantite': 1},
    ])
    def test_ajouter_identifiants_invalides_retourne_400(self, user_client, payload):
        res = user_client.post('/panier/ajouter', json=payload)
        assert res.status_code == 400

    def test_retirer_article_retourne_200(self, user_client):
        panier_db = [{'id_panier': 5}]
        with patch('app.execute_query', side_effect=[panier_db, None]):
            res = user_client.delete('/panier/retirer', json={'id_produit': 1})
        assert res.status_code == 200

    def test_retirer_panier_inexistant_retourne_404(self, user_client):
        with patch('app.execute_query', return_value=[]):
            res = user_client.delete('/panier/retirer', json={'id_produit': 1})
        assert res.status_code == 404

    def test_modifier_quantite_valide_retourne_200(self, user_client):
        panier_db = [{'id_panier': 5}]
        stock_db  = [{'quantite': 10}]
        with patch('app.execute_query', side_effect=[panier_db, stock_db]):
            with patch('app.call_procedure', return_value=None):
                res = user_client.put('/panier/modifier',
                                      json={'id_produit': 1, 'nouvelle_quantite': 3})
        assert res.status_code == 200

    def test_modifier_stock_insuffisant_retourne_409(self, user_client):
        panier_db = [{'id_panier': 5}]
        stock_db  = [{'quantite': 1}]
        with patch('app.execute_query', side_effect=[panier_db, stock_db]):
            res = user_client.put('/panier/modifier',
                                  json={'id_produit': 1, 'nouvelle_quantite': 5})
        assert res.status_code == 409


# ===========================================================================
# COMMANDES
# ===========================================================================

class TestCommandes:
    """POST /commande  |  GET /api/commandes  |  PUT /commande/<id>/annuler"""

    def test_get_commandes_non_connecte_retourne_401(self, client):
        res = client.get('/api/commandes')
        assert res.status_code == 401

    def test_get_commandes_retourne_liste(self, user_client):
        commandes_db = [
            {'id_commande': 1, 'statut': 'payee', 'total': '150.00',
             'date_commande': '2024-01-01', 'type_livraison': 'Standard',
             'client_nom': 'Dupont', 'client_prenom': 'Jean'}
        ]
        with patch('app.execute_query', return_value=commandes_db):
            res = user_client.get('/api/commandes')
        assert res.status_code == 200
        assert len(res.get_json()) == 1

    def test_passer_commande_panier_vide_retourne_400(self, user_client):
        livraison_db = [{'id_livraison': 1}]
        panier_db    = [{'id_panier': 5}]
        contenu_db   = []
        with patch('app.execute_query', side_effect=[livraison_db, panier_db, contenu_db]):
            res = user_client.post('/commande', json={'id_livraison': 1})
        assert res.status_code == 400

    def test_passer_commande_livraison_invalide_retourne_400(self, user_client):
        res = user_client.post('/commande', json={'id_livraison': 0})
        assert res.status_code == 400

    def test_passer_commande_livraison_inexistante_retourne_404(self, user_client):
        with patch('app.execute_query', return_value=[]):
            res = user_client.post('/commande', json={'id_livraison': 999})
        assert res.status_code == 404

    def test_annuler_commande_dans_delai_retourne_200(self, user_client):
        commande_db = [{'id_commande': 1, 'statut': 'en_attente',
                        'date_commande': datetime.now()}]
        with patch('app.execute_query', side_effect=[commande_db, None]):
            res = user_client.put('/commande/1/annuler')
        assert res.status_code == 200

    def test_annuler_commande_delai_depasse_retourne_400(self, user_client):
        date_ancienne = datetime.now() - timedelta(minutes=5)
        commande_db   = [{'id_commande': 1, 'statut': 'en_attente',
                          'date_commande': date_ancienne}]
        with patch('app.execute_query', return_value=commande_db):
            res = user_client.put('/commande/1/annuler')
        assert res.status_code == 400

    def test_annuler_commande_statut_non_attente_retourne_400(self, user_client):
        commande_db = [{'id_commande': 1, 'statut': 'payee',
                        'date_commande': datetime.now()}]
        with patch('app.execute_query', return_value=commande_db):
            res = user_client.put('/commande/1/annuler')
        assert res.status_code == 400

    def test_annuler_commande_inexistante_retourne_404(self, user_client):
        with patch('app.execute_query', return_value=[]):
            res = user_client.put('/commande/999/annuler')
        assert res.status_code == 404


# ===========================================================================
# AVIS
# ===========================================================================

class TestAvis:
    """POST /avis"""

    def test_avis_valide_retourne_201(self, user_client):
        with patch('app.execute_query', return_value=None):
            res = user_client.post('/avis', json={
                'id_produit': 1, 'note': 4, 'commentaire': 'Très bon produit'
            })
        assert res.status_code == 201

    @pytest.mark.parametrize('note', [0, 6, -1])
    def test_note_hors_plage_retourne_400(self, user_client, note):
        res = user_client.post('/avis', json={
            'id_produit': 1, 'note': note, 'commentaire': 'Test'
        })
        assert res.status_code == 400

    def test_avis_sans_commentaire_retourne_400(self, user_client):
        res = user_client.post('/avis', json={'id_produit': 1, 'note': 3})
        assert res.status_code == 400

    def test_avis_non_connecte_retourne_401(self, client):
        res = client.post('/avis', json={
            'id_produit': 1, 'note': 4, 'commentaire': 'Super'
        })
        assert res.status_code == 401


# ===========================================================================
# RETOURS
# ===========================================================================

class TestRetours:
    """POST /retour"""

    def test_retour_valide_retourne_201(self, user_client):
        commande_db = [{'id_commande': 1, 'id_user': 99, 'statut': 'payee'}]
        with patch('app.execute_query', side_effect=[commande_db, None]):
            res = user_client.post('/retour', json={
                'id_commande': 1, 'raison': 'Taille incorrecte'
            })
        assert res.status_code == 201

    def test_retour_raison_vide_retourne_400(self, user_client):
        res = user_client.post('/retour', json={'id_commande': 1, 'raison': '  '})
        assert res.status_code == 400

    def test_retour_commande_non_autorisee_retourne_403(self, user_client):
        # La route retourne 403 quand la commande n'existe pas ou n'appartient pas à l'utilisateur
        with patch('app.execute_query', return_value=[]):
            res = user_client.post('/retour', json={
                'id_commande': 999, 'raison': 'Raison valide'
            })
        assert res.status_code == 403

    def test_retour_non_connecte_retourne_401(self, client):
        res = client.post('/retour', json={'id_commande': 1, 'raison': 'Test'})
        assert res.status_code == 401
