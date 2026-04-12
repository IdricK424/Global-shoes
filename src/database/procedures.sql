DELIMITER $$

-- Procédure : modifier la quantité d'un produit dans le panier
CREATE PROCEDURE modifier_quantite_panier(
    IN p_id_panier INT,
    IN p_id_produit INT,
    IN p_nouvelle_quantite INT
)
BEGIN
        -- Validation des paramètres
        IF p_id_panier <= 0 OR p_id_produit <= 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Identifiant de panier et produit doivent être des entiers positifs';
        END IF;
    
        DELETE FROM Panier_Produit 
        WHERE id_panier = p_id_panier AND id_produit = p_id_produit;
    END $$
    
    DELIMITER ;
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Identifiant de panier et produit doivent être des entiers positifs';
    END IF;

    -- Si la nouvelle quantité est 0 ou négative, supprimer l'article
    IF p_nouvelle_quantite <= 0 THEN
        DELETE FROM Panier_Produit 
        WHERE id_panier = p_id_panier AND id_produit = p_id_produit;
    ELSE
        -- Sinon, mettre à jour la quantité
        UPDATE Panier_Produit 
        SET quantite = p_nouvelle_quantite
        WHERE id_panier = p_id_panier AND id_produit = p_id_produit;
    END IF;
END $$

-- Procédure : diminuer la quantité d'un produit dans le panier
CREATE PROCEDURE diminuer_quantite_panier(
    IN p_id_panier INT,
    IN p_id_produit INT,
    IN p_quantite_a_diminuer INT
)
BEGIN
    DECLARE v_quantite_actuelle INT DEFAULT 0;
    DECLARE v_nouvelle_quantite INT;

    -- Validation des paramètres
    IF p_id_panier <= 0 OR p_id_produit <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Identifiant de panier et produit doivent être des entiers positifs';
    END IF;

    IF p_quantite_a_diminuer <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'La quantité à diminuer doit être un entier positif';
    END IF;

    -- Récupérer la quantité actuelle
    SELECT quantite INTO v_quantite_actuelle
    FROM Panier_Produit
    WHERE id_panier = p_id_panier AND id_produit = p_id_produit;

    -- Vérifier si le produit existe dans le panier
    IF v_quantite_actuelle IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Produit non trouvé dans le panier';
    END IF;

    -- Calculer la nouvelle quantité
    SET v_nouvelle_quantite = v_quantite_actuelle - p_quantite_a_diminuer;

    -- Si la nouvelle quantité est 0 ou négative, supprimer l'article
    IF v_nouvelle_quantite <= 0 THEN
        DELETE FROM Panier_Produit 
        WHERE id_panier = p_id_panier AND id_produit = p_id_produit;
    ELSE
        -- Sinon, mettre à jour avec la nouvelle quantité
        UPDATE Panier_Produit 
        SET quantite = v_nouvelle_quantite
        WHERE id_panier = p_id_panier AND id_produit = p_id_produit;
    END IF;
END $$

-- Procédure : supprimer un produit du panier complètement
CREATE PROCEDURE supprimer_du_panier(
    IN p_id_panier INT,
    IN p_id_produit INT
)
BEGIN
    -- Validation des paramètres
    IF p_id_panier <= 0 OR p_id_produit <= 0 THEN
