USE boutique;

DELIMITER $$

CREATE PROCEDURE ajouter_produit(
    IN p_nom VARCHAR(150),
    IN p_description TEXT,
    IN p_prix DECIMAL(10,2),
    IN p_couleur VARCHAR(50),
    IN p_genre VARCHAR(50),
    IN p_type VARCHAR(50),
    IN p_id_categorie INT,
    IN p_id_fournisseur INT,
    IN p_id_marque INT
)
BEGIN
    INSERT INTO Produit (nom, description, prix, couleur, genre, type, id_categorie, id_fournisseur, id_marque)
    VALUES (p_nom, p_description, p_prix, p_couleur, p_genre, p_type, p_id_categorie, p_id_fournisseur, p_id_marque);
END $$

CREATE PROCEDURE ajouter_au_panier(
    IN p_id_panier INT,
    IN p_id_produit INT,
    IN p_quantite INT
)
BEGIN
    INSERT INTO Panier_Produit (id_panier, id_produit, quantite)
    VALUES (p_id_panier, p_id_produit, p_quantite)
    ON DUPLICATE KEY UPDATE quantite = quantite + p_quantite;
END $$

CREATE PROCEDURE creer_commande(
    IN p_id_user INT,
    IN p_id_livraison INT
)
BEGIN
    DECLARE total DECIMAL(10,2);

    SELECT SUM(pp.quantite * p.prix)
    INTO total
    FROM Panier pa
    JOIN Panier_Produit pp ON pa.id_panier = pp.id_panier
    JOIN Produit p ON pp.id_produit = p.id_produit
    WHERE pa.id_user = p_id_user;

    INSERT INTO Commande (id_user, id_livraison, total)
    VALUES (p_id_user, p_id_livraison, total);
END $$

CREATE PROCEDURE mettre_a_jour_stock(
    IN p_id_produit INT,
    IN p_quantite INT
)
BEGIN
    UPDATE Stock
    SET quantite = quantite - p_quantite
    WHERE id_produit = p_id_produit;
END $$

DELIMITER ;