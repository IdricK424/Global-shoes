USE boutique;

DELIMITER $$

-- Procédure : ajouter un nouveau produit au catalogue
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

-- Procédure : ajouter un produit au panier ou incrémenter sa quantité si déjà présent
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

-- Procédure : créer une commande en calculant le total depuis le panier
CREATE PROCEDURE creer_commande(
    IN p_id_user INT,
    IN p_id_livraison INT
)
BEGIN
    DECLARE v_total DECIMAL(10,2);

    -- Calcul du total à partir du panier de l'utilisateur
    SELECT SUM(pp.quantite * p.prix)
    INTO v_total
    FROM Panier pa
    JOIN Panier_Produit pp ON pa.id_panier = pp.id_panier
    JOIN Produit p ON pp.id_produit = p.id_produit
    WHERE pa.id_user = p_id_user;

    -- Insertion de la commande avec le total calculé
    INSERT INTO Commande (id_user, id_livraison, total)
    VALUES (p_id_user, p_id_livraison, v_total);
END $$

-- Procédure : décrémenter le stock après une commande
CREATE PROCEDURE mettre_a_jour_stock(
    IN p_id_produit INT,
    IN p_quantite INT
)
BEGIN
    UPDATE Stock
    SET quantite = quantite - p_quantite
    WHERE id_produit = p_id_produit;
END $$

-- Procédure : appliquer une promotion sur une catégorie entière
-- Réduit le prix de tous les produits actifs d'une catégorie d'un pourcentage donné
CREATE PROCEDURE appliquer_promotion_categorie(
    IN p_id_categorie INT,
    IN p_pourcentage DECIMAL(5,2)
)
BEGIN
    -- Validation : le pourcentage doit être entre 1 et 99
    IF p_pourcentage <= 0 OR p_pourcentage >= 100 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Le pourcentage de promotion doit être entre 1 et 99';
    END IF;

    UPDATE Produit
    SET prix = ROUND(prix * (1 - p_pourcentage / 100), 2)
    WHERE id_categorie = p_id_categorie
      AND statut = 'actif';
END $$

-- Procédure : réapprovisionner automatiquement les produits sous le seuil
-- Ajoute une quantité fixe à tous les stocks inférieurs à p_seuil
CREATE PROCEDURE reapprovisionner_stock(
    IN p_seuil INT,
    IN p_quantite_ajout INT
)
BEGIN
    UPDATE Stock
    SET quantite = quantite + p_quantite_ajout
    WHERE quantite < p_seuil;
END $$

DELIMITER ;