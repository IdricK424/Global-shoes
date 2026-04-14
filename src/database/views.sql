USE boutique;

-- Vue produits avec catégorie, marque et fournisseur joints
CREATE VIEW vue_produits_complets AS
SELECT p.id_produit, p.nom, p.prix, p.couleur, p.genre, p.type, p.statut,
       p.id_categorie, p.id_marque, p.id_fournisseur,
       c.nom AS categorie, m.nom AS marque, f.nom AS fournisseur
FROM Produit p
LEFT JOIN Categorie c ON p.id_categorie = c.id_categorie
LEFT JOIN Marque m ON p.id_marque = m.id_marque
LEFT JOIN Fournisseur f ON p.id_fournisseur = f.id_fournisseur;

-- Vue commandes avec client et mode de livraison
CREATE VIEW vue_commandes_details AS
SELECT c.id_commande, u.nom AS client_nom, u.prenom AS client_prenom,
       c.id_user, c.total, c.statut, c.date_commande, l.type_livraison
FROM Commande c
JOIN Utilisateur u ON c.id_user = u.id_user
JOIN Livraison l ON c.id_livraison = l.id_livraison;

-- Vue avis avec nom de l'utilisateur et du produit
CREATE VIEW vue_avis_produits AS
SELECT a.id_avis, a.id_produit, u.nom AS utilisateur, p.nom AS produit,
       a.note, a.commentaire, a.date_avis
FROM Avis a
JOIN Utilisateur u ON a.id_user = u.id_user
JOIN Produit p ON a.id_produit = p.id_produit;

-- Vue stock avec nom du produit
CREATE VIEW vue_stock_produits AS
SELECT p.id_produit, p.nom AS produit, s.quantite, s.entrepot
FROM Stock s
JOIN Produit p ON s.id_produit = p.id_produit;

-- Vue panier complet avec id_produit inclus pour permettre la modification
-- et le retrait des articles depuis le frontend
CREATE VIEW vue_panier_complet AS
SELECT pa.id_panier, u.nom AS utilisateur, p.id_produit, p.nom AS produit,
       pp.quantite, p.prix, (pp.quantite * p.prix) AS sous_total
FROM Panier pa
JOIN Utilisateur u ON pa.id_user = u.id_user
JOIN Panier_Produit pp ON pa.id_panier = pp.id_panier
JOIN Produit p ON pp.id_produit = p.id_produit;