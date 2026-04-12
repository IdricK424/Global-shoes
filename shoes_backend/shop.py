from flask import (
    Blueprint,
    Response,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from shoes_backend import db_configs
from shoes_backend.auth import login_required
from shoes_backend.db import get_connection, sql

shop_bp = Blueprint("shop", __name__, url_prefix="/shop")


@shop_bp.route("/index")
def listless_index():
    session.permanent = True
    # get a cursor
    catalogue = 0  # cur.fetchall()
    # close sursor, db and del ref to db
    # maybe pagination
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
    # pass
