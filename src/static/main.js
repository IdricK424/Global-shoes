/* ============================================================
   Global Shoes & Accessories — Utilitaires JavaScript partagés
   Gère : appels API, validation, session, alertes
   ============================================================ */

async function appelAPI(url, methode = 'GET', corps = null) {
    const options = {
        method: methode,
        headers: { 'Content-Type': 'application/json' }
    };
    if (corps) options.body = JSON.stringify(corps);

    try {
        const reponse = await fetch(url, options);
        const donnees = await reponse.json();
        if (reponse.status === 401) {
            window.location.href = '/page/connexion';
            return null;
        }
        return { statut: reponse.status, donnees };
    } catch (erreur) {
        console.error('Erreur réseau :', erreur);
        return { statut: 500, donnees: { erreur: 'Erreur réseau inattendue' } };
    }
}

function validerEmail(email) {
    return /^[\w.-]+@[\w.-]+\.\w{2,}$/.test(email);
}

function validerMotDePasse(mdp) {
    return typeof mdp === 'string' && mdp.length >= 8;
}

function definirErreurChamp(idChamp, message) {
    const champ = document.getElementById(idChamp);
    const erreur = champ?.nextElementSibling;
    if (!champ || !erreur) return;
    if (message) {
        champ.classList.add('invalide');
        erreur.textContent = message;
        erreur.classList.add('visible');
    } else {
        champ.classList.remove('invalide');
        erreur.classList.remove('visible');
    }
}

function afficherAlerte(idConteneur, message, type = 'erreur') {
    const el = document.getElementById(idConteneur);
    if (!el) return;
    el.textContent = message;
    el.className = `alerte alerte-${type} visible`;
    setTimeout(() => el.classList.remove('visible'), 5000);
}

function afficherEtoiles(note) {
    return '★'.repeat(note) + '☆'.repeat(5 - note);
}

function formaterPrix(montant) {
    return new Intl.NumberFormat('fr-CA', {
        style: 'currency', currency: 'CAD'
    }).format(montant);
}

function formaterDate(dateISO) {
    return new Date(dateISO).toLocaleDateString('fr-CA', {
        year: 'numeric', month: 'long', day: 'numeric'
    });
}

async function afficherLienAdminSiNecessaire() {
    const res = await appelAPI('/api/session');
    if (!res || res.donnees?.role !== 'admin') return;
    const liens = document.querySelector('.navbar__links');
    if (!liens || liens.querySelector('.lien-admin')) return;
    const lien = document.createElement('a');
    lien.href = '/page/admin';
    lien.textContent = 'Administration';
    lien.className = 'lien-admin';
    liens.prepend(lien);
}

async function majBadgePanier() {
    const badge = document.querySelector('.badge');
    if (!badge) return;
    const res = await appelAPI('/api/panier');
    if (res && res.statut === 200) {
        const nb = res.donnees.panier?.length || 0;
        badge.textContent = nb;
        badge.style.display = nb > 0 ? 'flex' : 'none';
    }
}