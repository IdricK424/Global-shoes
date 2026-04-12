USE boutique;

CREATE INDEX idx_utilisateur_email ON Utilisateur(email);
-- utile si on affiche  les utilisateurs par nom/prenom
CREATE INDEX idx_utilisateur_nom_prenom ON Utilisateur(nom, prenom);
CREATE INDEX idx_produit_nom ON Produit(nom);
CREATE INDEX idx_produit_categorie ON Produit(id_categorie);
CREATE INDEX idx_produit_marque ON Produit(id_marque);
CREATE INDEX idx_produit_fournisseur ON Produit(id_fournisseur);
-- retrouver rapidement le panier d'un utilisateur
CREATE INDEX idx_panier_user ON Panier(id_user);

CREATE INDEX idx_panier_produit_panier ON Panier_Produit(id_panier);
-- table d'association panier-produit
CREATE INDEX idx_panier_produit_produit ON Panier_Produit(id_produit);
-- historique des commandes d'un utilisateur
CREATE INDEX idx_commande_user ON Commande(id_user);
-- filtrage par type de livraison
CREATE INDEX idx_commande_livraison ON Commande(id_livraison);
-- retrouver le stock d'un produit
CREATE INDEX idx_stock_produit ON Stock(id_produit);

-- consulter les avis laisses par un utilisateur
CREATE INDEX idx_avis_user ON Avis(id_user);
-- consulter les avis d'un produit
CREATE INDEX idx_avis_produit ON Avis(id_produit);
-- retrouver les retours lies a une commande
CREATE INDEX idx_retour_commande ON Retour(id_commande);
-- consultation par date
CREATE INDEX idx_retour_date ON Retour(date_retour);
-- suivi par statut
CREATE INDEX idx_commande_statut ON Commande(statut);
-- avis d'un produit tries par date
CREATE INDEX idx_avis_produit_date ON Avis(id_produit, date_avis);
CREATE INDEX idx_produit_statut ON Produit(statut);