# Global-shoes
Projet de GLO-2005

iStructure du projet:
globalshoes/
├── app.py              # entry point
├── db.py               # DB connection helper
├── routes/
│   ├── auth.py
│   ├── products.py
│   ├── cart.py
│   ├── orders.py
│   └── admin.py
├── templates/          # Jinja2 HTML
│   └── index.html # entry for static files, extended by other templates
└── static/             # CSS,tailwind CDN, daisy ui, vanilla JS

================================
Routes:
auth.py — user identity

GET/POST /register — create account
GET/POST /login — authenticate, start session
GET /logout — clear session

products.py — the catalog

GET / or /products — browse catalog (with filters: category, brand, size, etc.)
GET /products/<id> — product detail page + stock + reviews
GET /search — search by name/category ? if not to hard

cart.py — shopping flow

POST /cart/add — add item (product + size)
GET /cart — view cart
POST /cart/remove — remove item
POST /cart/checkout — convert cart → commande

orders.py — post-purchase

GET /orders — user's order history
GET /orders/<id> — order detail + livraison status
POST /orders/<id>/return — submit retour

admin.py — gestionnaire only, protected by role check

CRUD on products, stock, categories, brands, suppliers
View all orders, update statuses
Sales reports (advanced SQL queries)
#################################################

flask.session — store logged-in user + role
before_request — role guard (redirect non-admins away from /admin/*)
flask_bcrypt — password hashing
sqlalchemy — talk to mysql (no ORM)
Jinja2 templates — render HTML server-side
