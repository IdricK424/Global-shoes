USE boutique;

CREATE INDEX idx_utilisateur_email ON Utilisateur(email);
CREATE INDEX idx_produit_nom ON Produit(nom);
CREATE INDEX idx_produit_categorie ON Produit(id_categorie);
CREATE INDEX idx_produit_marque ON Produit(id_marque);
CREATE INDEX idx_produit_fournisseur ON Produit(id_fournisseur);

CREATE INDEX idx_panier_user ON Panier(id_user);

CREATE INDEX idx_panier_produit_panier ON Panier_Produit(id_panier);
CREATE INDEX idx_panier_produit_produit ON Panier_Produit(id_produit);

CREATE INDEX idx_commande_user ON Commande(id_user);
CREATE INDEX idx_commande_livraison ON Commande(id_livraison);

CREATE INDEX idx_stock_produit ON Stock(id_produit);

CREATE INDEX idx_avis_user ON Avis(id_user);
CREATE INDEX idx_avis_produit ON Avis(id_produit);

CREATE INDEX idx_retour_commande ON Retour(id_commande);
CREATE INDEX idx_retour_date ON Retour(date_retour);
CREATE INDEX idx_commande_statut ON Commande(statut);