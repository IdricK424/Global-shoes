USE boutique;

-- Cette procédure crée une commande à partir du panier d’un utilisateur, calcule le total,
-- copie les produits du panier vers Commande_Produit, met à jour le stock et vide le panier.

DELIMITER $$

CREATE PROCEDURE CreerCommandeDepuisPanier(
    IN p_id_user INT,
    IN p_id_livraison INT
)
BEGIN
    DECLARE v_id_panier INT;
    DECLARE v_id_commande INT;
    DECLARE v_total DECIMAL(10,2);
    DECLARE v_nb_articles INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur lors de la creation de la commande.';
    END;

    START TRANSACTION;

    -- Vérifier l'existence du panier
    SELECT id_panier
    INTO v_id_panier
    FROM Panier
    WHERE id_user = p_id_user
    LIMIT 1;

    IF v_id_panier IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Aucun panier trouve pour cet utilisateur.';
    END IF;

    -- Vérifier que le panier contient des produits
    SELECT COUNT(*)
    INTO v_nb_articles
    FROM Panier_Produit
    WHERE id_panier = v_id_panier;

    IF v_nb_articles = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Le panier est vide.';
    END IF;

    -- Calculer le total de la commande
    SELECT SUM(pp.quantite * p.prix)
    INTO v_total
    FROM Panier_Produit pp
    JOIN Produit p ON pp.id_produit = p.id_produit
    WHERE pp.id_panier = v_id_panier;

    -- Créer la commande
    INSERT INTO Commande(id_user, id_livraison, total)
    VALUES (p_id_user, p_id_livraison, v_total);

    SET v_id_commande = LAST_INSERT_ID();

    -- Copier les produits du panier dans la commande
    INSERT INTO Commande_Produit(id_commande, id_produit, quantite, prix_unitaire)
    SELECT
        v_id_commande,
        pp.id_produit,
        pp.quantite,
        p.prix
    FROM Panier_Produit pp
    JOIN Produit p ON pp.id_produit = p.id_produit
    WHERE pp.id_panier = v_id_panier;

    -- Mettre à jour le stock
    UPDATE Stock s
    JOIN Panier_Produit pp ON s.id_produit = pp.id_produit
    SET s.quantite = s.quantite - pp.quantite
    WHERE pp.id_panier = v_id_panier;

    -- Vider le panier
    DELETE FROM Panier_Produit
    WHERE id_panier = v_id_panier;

    COMMIT;
END$$

DELIMITER ;

-- Cette gâchette empêche l’insertion d’un produit dans Commande_Produit si le stock disponible est insuffisant.
DELIMITER $$

CREATE TRIGGER trg_verifier_stock_avant_insert
BEFORE INSERT ON Commande_Produit
FOR EACH ROW
BEGIN
    DECLARE v_stock_total INT;

    SELECT COALESCE(SUM(quantite), 0)
    INTO v_stock_total
    FROM Stock
    WHERE id_produit = NEW.id_produit;

    IF v_stock_total < NEW.quantite THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Stock insuffisant pour ce produit.';
    END IF;
END$$

DELIMITER ;


-- gâchette pour historique sur les retours
DELIMITER $$

CREATE TRIGGER trg_journal_retour
AFTER INSERT ON Retour
FOR EACH ROW
BEGIN
    INSERT INTO Journal_Retour(id_retour, message)
    VALUES (NEW.id_retour, 'Un nouveau retour a ete enregistre.');
END$$

DELIMITER ;

-- fonction qui retourne la note moyenne d’un produit
DELIMITER $$

CREATE FUNCTION MoyenneAvisProduit(p_id_produit INT)
RETURNS DECIMAL(4,2)
DETERMINISTIC
BEGIN
    DECLARE v_moyenne DECIMAL(4,2);

    SELECT ROUND(AVG(note), 2)
    INTO v_moyenne
    FROM Avis
    WHERE id_produit = p_id_produit;

    RETURN IFNULL(v_moyenne, 0);
END$$

DELIMITER ;

DELIMITER $$

CREATE PROCEDURE HistoriqueTransactionsUtilisateur(
    IN p_email VARCHAR(150)
)
BEGIN
    DECLARE v_id_user INT;

    -- Chercher l'utilisateur à partir de son adresse courriel
    SELECT id_user
    INTO v_id_user
    FROM Utilisateur
    WHERE email = p_email
    LIMIT 1;

    -- Vérifier si l'utilisateur existe
    IF v_id_user IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Aucun utilisateur trouve avec cette adresse courriel.';
    END IF;

    -- Fonction qui Retourne l'historique des transactions
    SELECT
        u.nom,
        u.prenom,
        u.email,
        c.id_commande,
        c.date_commande,
        p.nom AS article_achete,
        cp.prix_unitaire,
        cp.quantite,
        (cp.prix_unitaire * cp.quantite) AS sous_total,
        c.statut
    FROM Utilisateur u
    JOIN Commande c ON u.id_user = c.id_user
    JOIN Commande_Produit cp ON c.id_commande = cp.id_commande
    JOIN Produit p ON cp.id_produit = p.id_produit
    WHERE u.id_user = c.id_user
    ORDER BY c.date_commande DESC, c.id_commande DESC, p.nom ASC;
END$$

DELIMITER ;