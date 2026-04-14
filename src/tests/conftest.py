"""
Configuration pytest pour Global-shoes.

On place src/ dans sys.path et on mocke le module 'config' (non versionné)
AVANT d'importer app, afin que db.py puisse résoudre DB_CONFIG sans vraie
connexion MySQL.  Toutes les interactions avec la BD sont ensuite mockées
dans chaque test via unittest.mock.patch.
"""
import sys
import os
from unittest.mock import MagicMock

# Ajouter src/ au chemin de recherche des modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Simuler config.py (fichier non versionné, créé manuellement par chaque dev)
sys.modules['config'] = MagicMock(DB_CONFIG={
    'host': 'localhost',
    'database': 'boutique',
    'user': 'root',
    'password': '',
})

import pytest
from app import app as flask_app  # noqa: E402


@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    return flask_app


@pytest.fixture
def client(app):
    """Client HTTP sans session active (utilisateur non connecté)."""
    return app.test_client()


@pytest.fixture
def admin_client(client):
    """Client HTTP avec une session admin active."""
    with client.session_transaction() as sess:
        sess['id_user'] = 1
        sess['role'] = 'admin'
    return client


@pytest.fixture
def user_client(client):
    """Client HTTP avec une session client (rôle non-admin) active."""
    with client.session_transaction() as sess:
        sess['id_user'] = 99
        sess['role'] = 'client'
    return client
