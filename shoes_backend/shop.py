from flask import (
    Blueprint,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy import text

from shoes_backend import sqlalchemy_db
from shoes_backend.auth import login_required

shop_bp = Blueprint("shop", __name__, url_prefix="/shop")


@shop_bp.route("/index")
def listless_index():
    session.permanent = True
    with sqlalchemy_db.engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM vue_produits_complets"))
        catalogue = rows.mappings().all()
    return render_template("shop/index.html", catalogue=catalogue)


@shop_bp.route("/index/<string:list>", methods=["GET", "POST"])
def index(list):
    if request.method == "POST":
        redirect(url_for("shop.search"))
    # get db, cursor and query to search specified item
    # cur.execute(sql.SQL("select * from {};").format(sql.Identifier(list)))
    catalogue = 0  # cur.fetchall()
    # close sursor, db and del ref to db
    return render_template("shop/index.html", catalogue=catalogue)


@shop_bp.route("/search")
def search():
    # item_name = request.args.get("item_name")
    # provider_name = request.args.get("provider_name")
    result = 0  # cur.fetchall()
    # depend on how we implement search
    # close sursor, db and del ref to db
    return render_template("shop/index.html", result=result)


# updating catalogue
@shop_bp.route("/edit", methods=["GET", "POST"])
# @admin_required to implement
def edit_catalogue():
    pass
