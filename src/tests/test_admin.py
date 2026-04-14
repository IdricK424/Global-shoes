"""
Tests des routes d'administration — Global-shoes
=================================================

Couverture :
  - Contrôle d'accès (non connecté → 401, rôle client → 403)
  - GET  /admin/commandes
  - PUT  /admin/commande/<id>/statut
  - GET  /admin/stocks
  - PUT  /admin/stock/<id_produit>
  - POST /admin/produit

La base de données est intégralement simulée (unittest.mock.patch) pour que
les tests puissent tourner sans MySQL.
"""

import json
import pytest
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Données de test réutilisables
# ---------------------------------------------------------------------------

COMMANDES_MOCK = [
    {
        'id_commande': 1,
        'nom_client': 'Marc Lefebvre',
        'total': 150.00,
        'statut': 'en_attente',
        'date_commande': '2024-01-15',
        'type_livraison': 'Standard',
    }
]

STOCKS_MOCK = [
    {'id_produit': 1, 'produit': 'Air Max 2024', 'quantite': 50, 'entrepot': 'A1'},
    {'id_produit': 2, 'produit': 'Boost Runner',  'quantite': 20, 'entrepot': 'B3'},
]

PRODUIT_VALIDE = {
    'nom':           'Sneaker Test',
    'description':   'Une chaussure créée pour les tests automatisés',
    'prix':          89.99,
    'couleur':       'Blanc',
    'genre':         'unisexe',
    'type':          'sport',
    'id_categorie':  1,
    'id_fournisseur': 1,
    'id_marque':     1,
}

STATUTS_VALIDES   = ['en_attente', 'payee', 'expediee', 'livree', 'annulee']
STATUTS_INVALIDES = ['livraison', 'termine', '', 'PAYEE', 'annule', 'shipped']


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _json(data):
    return json.dumps(data)


# ===========================================================================
# 1. Contrôle d'accès
# ===========================================================================

class TestControleAcces:
    """
    Vérifie que toutes les routes /admin/* sont bien protégées :
      - utilisateur non connecté  → 401
      - utilisateur connecté en tant que 'client' → 403
    """

    ROUTES = [
        ('GET',    '/admin/commandes',            None),
        ('GET',    '/admin/stocks',               None),
        ('GET',    '/admin/statistiques',         None),
        ('POST',   '/admin/produit',              PRODUIT_VALIDE),
        ('POST',   '/admin/promotion',            {'id_categorie': 1, 'pourcentage': 10}),
        ('POST',   '/admin/reapprovisionner',     {'seuil': 5, 'quantite_ajout': 50}),
        ('PUT',    '/admin/commande/1/statut',    {'statut': 'payee'}),
        ('PUT',    '/admin/stock/1',              {'quantite': 10}),
    ]

    @pytest.mark.parametrize('methode,url,corps', ROUTES)
    def test_non_connecte_retourne_401(self, methode, url, corps, client):
        kwargs = {'content_type': 'application/json'}
        if corps:
            kwargs['data'] = _json(corps)
        resp = getattr(client, methode.lower())(url, **kwargs)
        assert resp.status_code == 401, (
            f"{methode} {url} devrait retourner 401 pour un utilisateur non connecté"
        )

    @pytest.mark.parametrize('methode,url,corps', ROUTES)
    def test_role_client_retourne_403(self, methode, url, corps, user_client):
        kwargs = {'content_type': 'application/json'}
        if corps:
            kwargs['data'] = _json(corps)
        resp = getattr(user_client, methode.lower())(url, **kwargs)
        assert resp.status_code == 403, (
            f"{methode} {url} devrait retourner 403 pour un rôle 'client'"
        )


# ===========================================================================
# 2. GET /admin/commandes
# ===========================================================================

class TestGetToutesCommandes:

    def test_retourne_liste_des_commandes(self, admin_client):
        with patch('app.execute_query', return_value=COMMANDES_MOCK):
            resp = admin_client.get('/admin/commandes')

        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]['id_commande'] == 1
        assert data[0]['statut'] == 'en_attente'

    def test_retourne_liste_vide_si_aucune_commande(self, admin_client):
        with patch('app.execute_query', return_value=[]):
            resp = admin_client.get('/admin/commandes')

        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.execute_query', side_effect=Exception('Connexion refusée')):
            resp = admin_client.get('/admin/commandes')

        assert resp.status_code == 500
        assert 'erreur' in resp.get_json()


# ===========================================================================
# 3. PUT /admin/commande/<id>/statut
# ===========================================================================

class TestMettreAJourStatutCommande:

    @pytest.mark.parametrize('statut', STATUTS_VALIDES)
    def test_statut_valide_retourne_200(self, statut, admin_client):
        with patch('app.execute_query', return_value=None):
            resp = admin_client.put(
                '/admin/commande/1/statut',
                data=_json({'statut': statut}),
                content_type='application/json',
            )
        assert resp.status_code == 200
        assert 'message' in resp.get_json()

    @pytest.mark.parametrize('statut', STATUTS_INVALIDES)
    def test_statut_invalide_retourne_400(self, statut, admin_client):
        resp = admin_client.put(
            '/admin/commande/1/statut',
            data=_json({'statut': statut}),
            content_type='application/json',
        )
        assert resp.status_code == 400
        assert 'erreur' in resp.get_json()

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.execute_query', side_effect=Exception('Timeout')):
            resp = admin_client.put(
                '/admin/commande/1/statut',
                data=_json({'statut': 'payee'}),
                content_type='application/json',
            )
        assert resp.status_code == 500

    def test_commande_inexistante_mise_a_jour_silencieuse(self, admin_client):
        """
        MySQL n'errore pas si l'UPDATE ne touche aucune ligne ;
        la route retourne quand même 200.
        """
        with patch('app.execute_query', return_value=None):
            resp = admin_client.put(
                '/admin/commande/99999/statut',
                data=_json({'statut': 'livree'}),
                content_type='application/json',
            )
        assert resp.status_code == 200


# ===========================================================================
# 4. GET /admin/stocks
# ===========================================================================

class TestGetStocks:

    def test_retourne_tous_les_stocks(self, admin_client):
        with patch('app.execute_query', return_value=STOCKS_MOCK):
            resp = admin_client.get('/admin/stocks')

        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]['produit'] == 'Air Max 2024'

    def test_retourne_liste_vide(self, admin_client):
        with patch('app.execute_query', return_value=[]):
            resp = admin_client.get('/admin/stocks')

        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.execute_query', side_effect=Exception('BD indisponible')):
            resp = admin_client.get('/admin/stocks')

        assert resp.status_code == 500


# ===========================================================================
# 5. PUT /admin/stock/<id_produit>
# ===========================================================================

class TestMettreAJourStock:

    @pytest.mark.parametrize('quantite', [0, 1, 50, 9999])
    def test_quantite_valide_retourne_200(self, quantite, admin_client):
        with patch('app.execute_query', return_value=None):
            resp = admin_client.put(
                '/admin/stock/1',
                data=_json({'quantite': quantite}),
                content_type='application/json',
            )
        assert resp.status_code == 200
        assert 'message' in resp.get_json()

    @pytest.mark.parametrize('quantite', [-1, -100])
    def test_quantite_negative_retourne_400(self, quantite, admin_client):
        resp = admin_client.put(
            '/admin/stock/1',
            data=_json({'quantite': quantite}),
            content_type='application/json',
        )
        assert resp.status_code == 400
        assert 'erreur' in resp.get_json()

    @pytest.mark.parametrize('quantite', ['abc', None, ''])
    def test_quantite_non_entier_retourne_400(self, quantite, admin_client):
        resp = admin_client.put(
            '/admin/stock/1',
            data=_json({'quantite': quantite}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.execute_query', side_effect=Exception('Verrou BD')):
            resp = admin_client.put(
                '/admin/stock/1',
                data=_json({'quantite': 10}),
                content_type='application/json',
            )
        assert resp.status_code == 500


# ===========================================================================
# 6. POST /admin/produit
# ===========================================================================

class TestAjouterProduit:

    def test_produit_valide_retourne_201(self, admin_client):
        with patch('app.call_procedure', return_value=None):
            resp = admin_client.post(
                '/admin/produit',
                data=_json(PRODUIT_VALIDE),
                content_type='application/json',
            )
        assert resp.status_code == 201
        assert resp.get_json()['message'] == 'Produit ajouté avec succès'

    def test_nom_vide_retourne_400(self, admin_client):
        donnees = {**PRODUIT_VALIDE, 'nom': ''}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400
        assert 'erreur' in resp.get_json()

    def test_nom_espaces_seulement_retourne_400(self, admin_client):
        donnees = {**PRODUIT_VALIDE, 'nom': '   '}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('prix', [0, -1, -0.01])
    def test_prix_nul_ou_negatif_retourne_400(self, prix, admin_client):
        donnees = {**PRODUIT_VALIDE, 'prix': prix}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('prix', ['gratuit', None, ''])
    def test_prix_non_numerique_retourne_400(self, prix, admin_client):
        donnees = {**PRODUIT_VALIDE, 'prix': prix}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('champ', ['id_categorie', 'id_fournisseur', 'id_marque'])
    def test_id_nul_retourne_400(self, champ, admin_client):
        donnees = {**PRODUIT_VALIDE, champ: 0}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('champ', ['id_categorie', 'id_fournisseur', 'id_marque'])
    def test_id_negatif_retourne_400(self, champ, admin_client):
        donnees = {**PRODUIT_VALIDE, champ: -5}
        resp = admin_client.post(
            '/admin/produit',
            data=_json(donnees),
            content_type='application/json',
        )
        assert resp.status_code == 400

    def test_json_vide_retourne_400(self, admin_client):
        """Envoyer {} → nom vide → 400."""
        resp = admin_client.post(
            '/admin/produit',
            data=_json({}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    def test_procedure_appelle_avec_bons_parametres(self, admin_client):
        with patch('app.call_procedure') as mock_proc:
            mock_proc.return_value = None
            admin_client.post(
                '/admin/produit',
                data=_json(PRODUIT_VALIDE),
                content_type='application/json',
            )
        mock_proc.assert_called_once_with('ajouter_produit', (
            'Sneaker Test',
            'Une chaussure créée pour les tests automatisés',
            89.99,
            'Blanc',
            'unisexe',
            'sport',
            1, 1, 1,
        ))

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.call_procedure', side_effect=Exception('Procédure échouée')):
            resp = admin_client.post(
                '/admin/produit',
                data=_json(PRODUIT_VALIDE),
                content_type='application/json',
            )
        assert resp.status_code == 500
        assert 'erreur' in resp.get_json()


# ===========================================================================
# 7. GET /admin/statistiques
# ===========================================================================

STATS_MOCK = [
    {'statut': 'payee',      'nb_commandes': 5, 'revenus_total': 750.00,
     'panier_moyen': 150.00, 'commande_min': 80.00, 'commande_max': 250.00},
    {'statut': 'en_attente', 'nb_commandes': 2, 'revenus_total': 200.00,
     'panier_moyen': 100.00, 'commande_min': 90.00, 'commande_max': 110.00},
]


class TestGetStatistiques:

    def test_retourne_liste_par_statut(self, admin_client):
        with patch('app.execute_query', return_value=STATS_MOCK):
            resp = admin_client.get('/admin/statistiques')
        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]['statut'] == 'payee'
        assert data[0]['nb_commandes'] == 5

    def test_retourne_liste_vide_si_aucune_commande(self, admin_client):
        with patch('app.execute_query', return_value=[]):
            resp = admin_client.get('/admin/statistiques')
        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_erreur_base_de_donnees_retourne_500(self, admin_client):
        with patch('app.execute_query', side_effect=Exception('BD hors ligne')):
            resp = admin_client.get('/admin/statistiques')
        assert resp.status_code == 500


# ===========================================================================
# 8. POST /admin/promotion
# ===========================================================================

class TestAppliquerPromotion:

    def test_promotion_valide_retourne_200(self, admin_client):
        with patch('app.call_procedure', return_value=None):
            resp = admin_client.post(
                '/admin/promotion',
                data=_json({'id_categorie': 1, 'pourcentage': 20}),
                content_type='application/json',
            )
        assert resp.status_code == 200
        assert 'message' in resp.get_json()

    @pytest.mark.parametrize('id_cat', [0, -1, 'abc', None])
    def test_id_categorie_invalide_retourne_400(self, id_cat, admin_client):
        resp = admin_client.post(
            '/admin/promotion',
            data=_json({'id_categorie': id_cat, 'pourcentage': 20}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('pct', [0, 100, -5, 150])
    def test_pourcentage_hors_plage_retourne_400(self, pct, admin_client):
        resp = admin_client.post(
            '/admin/promotion',
            data=_json({'id_categorie': 1, 'pourcentage': pct}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    def test_json_absent_retourne_400(self, admin_client):
        resp = admin_client.post(
            '/admin/promotion',
            data='pas du json',
            content_type='text/plain',
        )
        assert resp.status_code == 400

    def test_erreur_procedure_retourne_500(self, admin_client):
        with patch('app.call_procedure', side_effect=Exception('Procédure échouée')):
            resp = admin_client.post(
                '/admin/promotion',
                data=_json({'id_categorie': 1, 'pourcentage': 15}),
                content_type='application/json',
            )
        assert resp.status_code == 500


# ===========================================================================
# 9. POST /admin/reapprovisionner
# ===========================================================================

class TestReapprovisionner:

    def test_reapprovisionnement_valide_retourne_200(self, admin_client):
        with patch('app.call_procedure', return_value=None):
            resp = admin_client.post(
                '/admin/reapprovisionner',
                data=_json({'seuil': 5, 'quantite_ajout': 50}),
                content_type='application/json',
            )
        assert resp.status_code == 200
        assert 'message' in resp.get_json()

    def test_seuil_zero_accepte(self, admin_client):
        """seuil = 0 est valide (réapprovisionne tous les stocks à zéro)."""
        with patch('app.call_procedure', return_value=None):
            resp = admin_client.post(
                '/admin/reapprovisionner',
                data=_json({'seuil': 0, 'quantite_ajout': 10}),
                content_type='application/json',
            )
        assert resp.status_code == 200

    @pytest.mark.parametrize('seuil', [-1, -10])
    def test_seuil_negatif_retourne_400(self, seuil, admin_client):
        resp = admin_client.post(
            '/admin/reapprovisionner',
            data=_json({'seuil': seuil, 'quantite_ajout': 10}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    @pytest.mark.parametrize('qte', [0, -1, -50])
    def test_quantite_ajout_invalide_retourne_400(self, qte, admin_client):
        resp = admin_client.post(
            '/admin/reapprovisionner',
            data=_json({'seuil': 5, 'quantite_ajout': qte}),
            content_type='application/json',
        )
        assert resp.status_code == 400

    def test_json_absent_retourne_400(self, admin_client):
        resp = admin_client.post(
            '/admin/reapprovisionner',
            data='pas du json',
            content_type='text/plain',
        )
        assert resp.status_code == 400

    def test_erreur_procedure_retourne_500(self, admin_client):
        with patch('app.call_procedure', side_effect=Exception('Procédure échouée')):
            resp = admin_client.post(
                '/admin/reapprovisionner',
                data=_json({'seuil': 5, 'quantite_ajout': 50}),
                content_type='application/json',
            )
        assert resp.status_code == 500
