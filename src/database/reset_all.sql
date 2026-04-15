-- reset_all.sql
-- Remet la base de données à zéro : supprime tout et recrée la structure vide.
-- Après exécution, relancer dans l'ordre :
--   1. procedures.sql
--   2. views.sql
--   3. indexes.sql
--   4. data_full.sql  (ou data.sql pour les données de test minimales)

DROP DATABASE IF EXISTS boutique;
CREATE DATABASE boutique;
USE boutique;

CREATE TABLE Utilisateur (
    id_user INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    adresse VARCHAR(255),
    mot_de_passe VARCHAR(255) NOT NULL,
    role ENUM('client', 'admin') DEFAULT 'client',
    date_inscription DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Categorie (
    id_categorie INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL
);

CREATE TABLE Marque (
    id_marque INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL
);

CREATE TABLE Fournisseur (
    id_fournisseur INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    contact VARCHAR(150),
    adresse VARCHAR(255),
    delai_livraison INT
);

CREATE TABLE Livraison (
    id_livraison INT AUTO_INCREMENT PRIMARY KEY,
    type_livraison VARCHAR(100) NOT NULL,
    prix DECIMAL(10,2) NOT NULL,
    delai_estime INT NOT NULL
);

CREATE TABLE Produit (
    id_produit INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    description TEXT,
    prix DECIMAL(10,2) NOT NULL,
    couleur VARCHAR(50),
    genre VARCHAR(50),
    type VARCHAR(50),
    statut ENUM('actif', 'inactif') DEFAULT 'actif',
    id_categorie INT,
    id_fournisseur INT,
    id_marque INT,
    FOREIGN KEY (id_categorie) REFERENCES Categorie(id_categorie),
    FOREIGN KEY (id_fournisseur) REFERENCES Fournisseur(id_fournisseur),
    FOREIGN KEY (id_marque) REFERENCES Marque(id_marque)
);

CREATE TABLE Panier (
    id_panier INT AUTO_INCREMENT PRIMARY KEY,
    id_user INT NOT NULL,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_user) REFERENCES Utilisateur(id_user)
);

CREATE TABLE Panier_Produit (
    id_panier INT NOT NULL,
    id_produit INT NOT NULL,
    quantite INT NOT NULL DEFAULT 1 CHECK (quantite > 0),
    PRIMARY KEY (id_panier, id_produit),
    FOREIGN KEY (id_panier) REFERENCES Panier(id_panier),
    FOREIGN KEY (id_produit) REFERENCES Produit(id_produit)
);

CREATE TABLE Commande (
    id_commande INT AUTO_INCREMENT PRIMARY KEY,
    id_user INT NOT NULL,
    id_livraison INT NOT NULL,
    date_commande DATETIME DEFAULT CURRENT_TIMESTAMP,
    statut ENUM('en_attente', 'payee', 'expediee', 'livree', 'annulee') DEFAULT 'en_attente',
    total DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_user) REFERENCES Utilisateur(id_user),
    FOREIGN KEY (id_livraison) REFERENCES Livraison(id_livraison)
);

CREATE TABLE Stock (
    id_stock INT AUTO_INCREMENT PRIMARY KEY,
    id_produit INT NOT NULL,
    quantite INT NOT NULL CHECK (quantite >= 0),
    entrepot VARCHAR(150),
    FOREIGN KEY (id_produit) REFERENCES Produit(id_produit)
);

CREATE TABLE Retour (
    id_retour INT AUTO_INCREMENT PRIMARY KEY,
    id_commande INT NOT NULL,
    raison TEXT,
    date_retour DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_commande) REFERENCES Commande(id_commande)
);

CREATE TABLE Avis (
    id_avis INT AUTO_INCREMENT PRIMARY KEY,
    id_user INT NOT NULL,
    id_produit INT NOT NULL,
    note INT CHECK (note BETWEEN 1 AND 5),
    commentaire TEXT,
    date_avis DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_user) REFERENCES Utilisateur(id_user),
    FOREIGN KEY (id_produit) REFERENCES Produit(id_produit)
);

CREATE TABLE HistoriqueStatutCommande (
    id_historique INT AUTO_INCREMENT PRIMARY KEY,
    id_commande   INT NOT NULL,
    ancien_statut ENUM('en_attente','payee','expediee','livree','annulee') NOT NULL,
    nouveau_statut ENUM('en_attente','payee','expediee','livree','annulee') NOT NULL,
    date_changement DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_commande) REFERENCES Commande(id_commande)
);
