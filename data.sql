USE boutique;

INSERT INTO Utilisateur (nom, prenom, email, adresse, mot_de_passe, role)
VALUES
('Tremblay', 'Isaac', 'isaac@example.com', '2325 Rue de la Vie-Etudiante', 'hash1', 'client'),
('Gagnon', 'Marie', 'marie@example.com', '12 Rue Cartier', 'hash2', 'client'),
('Roy', 'Alex', 'alex@example.com', '88 Boulevard Charest', 'hash3', 'client'),
('Lavoie', 'Sophie', 'sophie@example.com', '45 Avenue Myrand', 'hash4', 'client'),
('Admin', 'Root', 'admin@example.com', '1 Place Québec', 'hash5', 'admin');

INSERT INTO Categorie (nom)
VALUES ('Chaussures'), ('Bottes'), ('Sandales'), ('Espadrilles'), ('Talons');

INSERT INTO Marque (nom)
VALUES ('Nike'), ('Adidas'), ('Puma'), ('Timberland'), ('Converse');

INSERT INTO Fournisseur (nom, contact, adresse, delai_livraison)
VALUES
('GlobalSupply', 'contact@globalsupply.com', 'Toronto', 5),
('ShoeMaster', 'info@shoemaster.com', 'Montreal', 3),
('FootWorld', 'support@footworld.com', 'Vancouver', 7);

INSERT INTO Livraison (type_livraison, prix, delai_estime)
VALUES
('Standard', 5.99, 5),
('Express', 12.99, 2),
('Pickup', 0.00, 1);

INSERT INTO Produit (nom, description, prix, couleur, genre, type, id_categorie, id_fournisseur, id_marque)
VALUES
('Air Max 90', 'Chaussure de sport iconique', 149.99, 'Blanc', 'Homme', 'Sport', 1, 1, 1),
('Ultraboost', 'Chaussure de course', 179.99, 'Noir', 'Femme', 'Course', 1, 2, 2),
('Puma Runner', 'Chaussure légère', 89.99, 'Bleu', 'Homme', 'Sport', 1, 3, 3),
('Timberland Classic', 'Botte résistante', 199.99, 'Brun', 'Homme', 'Botte', 2, 1, 4),
('Converse All Star', 'Chaussure classique', 69.99, 'Rouge', 'Unisexe', 'Casual', 4, 2, 5),
('Sandale Été', 'Sandale confortable', 39.99, 'Beige', 'Femme', 'Sandale', 3, 3, 3),
('Talons Élégants', 'Chaussure chic', 89.99, 'Noir', 'Femme', 'Talon', 5, 1, 2),
('Espadrille Confort', 'Espadrille légère', 59.99, 'Gris', 'Homme', 'Casual', 4, 2, 1),
('Botte Hiver', 'Botte chaude', 129.99, 'Noir', 'Unisexe', 'Hiver', 2, 3, 4),
('Chaussure Ville', 'Chaussure élégante', 109.99, 'Marron', 'Homme', 'Ville', 1, 1, 5);

INSERT INTO Panier (id_user)
VALUES (1), (2), (3);

INSERT INTO Panier_Produit (id_panier, id_produit, quantite)
VALUES
(1, 1, 1),
(1, 5, 2),
(2, 2, 1),
(3, 4, 1),
(3, 7, 1);

INSERT INTO Commande (id_user, id_livraison, total)
VALUES
(1, 1, 219.98),
(2, 2, 179.99),
(3, 3, 199.99);

INSERT INTO Avis (id_user, id_produit, note, commentaire)
VALUES
(1, 1, 5, 'Super confortable'),
(2, 2, 4, 'Très bonne chaussure'),
(3, 4, 5, 'Parfait pour l’hiver');

INSERT INTO Stock (id_produit, quantite, entrepot)
VALUES
(1, 50, 'Québec'),
(2, 40, 'Montréal'),
(3, 60, 'Toronto'),
(4, 30, 'Québec'),
(5, 80, 'Montréal'),
(6, 25, 'Vancouver'),
(7, 45, 'Québec'),
(8, 70, 'Toronto'),
(9, 20, 'Montréal'),
(10, 55, 'Québec');