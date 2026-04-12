USE boutique;

SELECT * FROM Utilisateur;
SELECT nom, prenom, email FROM Utilisateur WHERE role = 'client';

INSERT INTO Utilisateur (nom, prenom, email, adresse, mot_de_passe)
VALUES ('Test', 'User', 'test@example.com', 'Adresse test', 'hash');

UPDATE Utilisateur SET adresse = 'Nouvelle adresse' WHERE id_user = 1;
DELETE FROM Utilisateur WHERE id_user = 5;

SELECT * FROM Categorie;
SELECT * FROM Marque;
SELECT * FROM Fournisseur;

SELECT nom FROM Categorie ORDER BY nom;

INSERT INTO Categorie (nom) VALUES ('Running');
UPDATE Marque SET nom = 'Nike Inc.' WHERE id_marque = 1;

SELECT * FROM Produit;
SELECT nom, prix FROM Produit ORDER BY prix DESC;
SELECT * FROM Produit WHERE prix BETWEEN 50 AND 150;
SELECT * FROM Produit WHERE nom LIKE '%Air%';

SELECT p.*, c.nom AS categorie, m.nom AS marque
FROM Produit p
JOIN Categorie c ON p.id_categorie = c.id_categorie
JOIN Marque m ON p.id_marque = m.id_marque;

SELECT p.nom, p.prix, f.nom AS fournisseur
FROM Produit p
JOIN Fournisseur f ON p.id_fournisseur = f.id_fournisseur;

INSERT INTO Produit (nom, description, prix, couleur, genre, type, id_categorie, id_fournisseur, id_marque)
VALUES ('Test Shoe', 'Produit test', 49.99, 'Noir', 'Homme', 'Test', 1, 1, 1);

UPDATE Produit SET statut = 'inactif' WHERE id_produit = 10;

SELECT p.nom, s.quantite
FROM Stock s
JOIN Produit p ON s.id_produit = p.id_produit;

UPDATE Stock SET quantite = quantite - 1 WHERE id_produit = 1;

SELECT * FROM Panier;

SELECT pp.id_panier, p.nom, pp.quantite
FROM Panier_Produit pp
JOIN Produit p ON pp.id_produit = p.id_produit
WHERE id_panier = 1;

INSERT INTO Panier (id_user) VALUES (4);

INSERT INTO Panier_Produit (id_panier, id_produit, quantite)
VALUES (1, 3, 1);

UPDATE Panier_Produit SET quantite = 2
WHERE id_panier = 1 AND id_produit = 1;

DELETE FROM Panier_Produit WHERE id_panier = 1 AND id_produit = 5;

SELECT * FROM Commande;

SELECT c.id_commande, u.nom, u.prenom, c.total, c.statut
FROM Commande c
JOIN Utilisateur u ON c.id_user = u.id_user;

SELECT c.id_commande, p.nom, pp.quantite
FROM Commande c
JOIN Panier p2 ON c.id_user = p2.id_user
JOIN Panier_Produit pp ON p2.id_panier = pp.id_panier
JOIN Produit p ON pp.id_produit = p.id_produit
WHERE c.id_commande = 1;

INSERT INTO Commande (id_user, id_livraison, total)
VALUES (4, 1, 129.99);

UPDATE Commande SET statut = 'expediee' WHERE id_commande = 1;

SELECT u.nom, p.nom AS produit, a.note, a.commentaire
FROM Avis a
JOIN Utilisateur u ON a.id_user = u.id_user
JOIN Produit p ON a.id_produit = p.id_produit;

INSERT INTO Avis (id_user, id_produit, note, commentaire)
VALUES (4, 2, 5, 'Excellent produit');

SELECT r.id_retour, u.nom, c.id_commande, r.raison
FROM Retour r
JOIN Commande c ON r.id_commande = c.id_commande
JOIN Utilisateur u ON c.id_user = u.id_user;

INSERT INTO Retour (id_commande, raison)
VALUES (1, 'Taille incorrecte');

SELECT c.nom, COUNT(p.id_produit) AS nb_produits
FROM Categorie c
LEFT JOIN Produit p ON c.id_categorie = p.id_categorie
GROUP BY c.id_categorie;

SELECT m.nom, AVG(p.prix) AS prix_moyen
FROM Marque m
JOIN Produit p ON m.id_marque = p.id_marque
GROUP BY m.id_marque;

SELECT u.nom, SUM(c.total) AS total_depense
FROM Utilisateur u
JOIN Commande c ON u.id_user = c.id_user
GROUP BY u.id_user
ORDER BY total_depense DESC;

SELECT p.nom, s.quantite
FROM Produit p
JOIN Stock s ON p.id_produit = s.id_produit
WHERE s.quantite < 30;

SELECT p.nom, COUNT(a.id_avis) AS nb_avis, AVG(a.note) AS note_moyenne
FROM Produit p
LEFT JOIN Avis a ON p.id_produit = a.id_produit
GROUP BY p.id_produit
ORDER BY note_moyenne DESC;