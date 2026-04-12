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

chart_bp = Blueprint("chart", __name__, url_prefix="/chart")

# adding an anime


@chart_bp.route("/edit", methods=["GET", "PUT"])
@login_required
def add_anime():
    return "adding"


# droppingan anime
@chart_bp.route("/edit", methods=["GET", "PUT"])
@login_required
def delete_anime():
    return "deleting"
