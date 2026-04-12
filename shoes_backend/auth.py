import functools

from bcrypt import checkpw, gensalt, hashpw
from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from itsdangerous.exc import BadSignature, SignatureExpired
from itsdangerous.url_safe import URLSafeTimedSerializer as Serializer
from sqlalchemy import text

from shoes_backend import sqlalchemy_db


# --- Access control decorators ---


def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if not g.get("user"):
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


def admin_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        user = g.get("user")
        if not user or user["role"] != "admin":
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# --- DB helpers ---


def _find_user_by_email(conn, email):
    result = conn.execute(
        text("SELECT * FROM Utilisateur WHERE email = :email").bindparams(email=email)
    )
    return result.mappings().first()


def _find_user_by_id(conn, user_id):
    result = conn.execute(
        text("SELECT * FROM Utilisateur WHERE id_user = :id").bindparams(id=user_id)
    )
    return result.mappings().first()


def _hash_password(password: str) -> bytes:
    return hashpw(password.encode("utf-8"), gensalt())


def _verify_password(password: str, hashed) -> bool:
    return checkpw(password.encode("utf-8"), bytes(hashed))


# --- Token helpers ---


def get_reset_token(user_id):
    s = Serializer(str(current_app.config["SECRET_KEY"]))
    return s.dumps({"user_id": str(user_id)})


def verify_reset_token(token, expire_sec=900):
    s = Serializer(str(current_app.config["SECRET_KEY"]))
    try:
        user_id = s.loads(token, max_age=expire_sec)["user_id"]
    except BadSignature, SignatureExpired:
        return ""
    return user_id


# --- Routes ---


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    session.permanent = True

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("Please fill in all fields.", "failure")
            return render_template("auth/login.html")

        with sqlalchemy_db.engine.connect() as conn:
            user = _find_user_by_email(conn, email)

        if not user:
            flash("Email not found.", "failure")
        elif not _verify_password(password, user["mot_de_passe"]):
            flash("Incorrect password.", "warning")
        else:
            session["user_id"] = user["id_user"]
            return redirect(url_for("home"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    g.pop("user", None)
    return redirect(url_for("home"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nom = request.form.get("nom")
        prenom = request.form.get("prenom")
        email = request.form.get("email")
        password = request.form.get("password")
        password_two = request.form.get("password-two")

        if not all([nom, prenom, email, password, password_two]):
            flash("Please fill in all fields.", "failure")
            return render_template("auth/register.html")

        if password != password_two:
            flash("Passwords do not match.", "failure")
            return render_template("auth/register.html")

        with sqlalchemy_db.engine.connect() as conn:
            if _find_user_by_email(conn, email):
                flash("Email already taken.", "failure")
                return render_template("auth/register.html")

            conn.execute(
                text(
                    "INSERT INTO Utilisateur (nom, prenom, email, mot_de_passe) "
                    "VALUES (:nom, :prenom, :email, :pw)"
                ).bindparams(
                    nom=nom, prenom=prenom, email=email, pw=_hash_password(password)
                )
            )
            conn.commit()

        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/reset", methods=["GET", "POST"])
def reset():
    if request.method == "POST":
        email = request.form.get("email")
        item_to_reset = request.form.get("reset")

        with sqlalchemy_db.engine.connect() as conn:
            user = _find_user_by_email(conn, email)

        if not user:
            flash("No account found with that email.", "warning")
        elif item_to_reset == "password":
            token = get_reset_token(user["id_user"])
            # send_reset_password(user, token)  # to implement
            return render_template("auth/checkEmail.html")
        elif item_to_reset == "username":
            # send_reset_username(user)  # to implement
            return render_template("auth/checkEmail.html")
        else:
            flash("Must select which information you forgot.", "warning")

    return render_template("auth/reset.html")


@auth_bp.route("/reset-token", methods=["GET", "POST"])
def verified_reset():
    token = request.args.get("token") or request.form.get("token")

    if not token:
        flash("Missing reset token.", "failure")
        return redirect(url_for("auth.reset"))

    user_id = verify_reset_token(token)

    if not user_id:
        flash("Invalid or expired reset token.", "failure")
        return redirect(url_for("auth.reset"))

    if request.method == "POST":
        return _handle_password_reset(token, user_id)

    with sqlalchemy_db.engine.connect() as conn:
        user = _find_user_by_id(conn, user_id)

    if not user:
        return render_template("auth/errorResettingPassword.html")

    return render_template("auth/resetPassword.html", token=token)


def _handle_password_reset(token, user_id):
    password = request.form.get("password")
    password_two = request.form.get("password_two")

    if not password or not password_two:
        flash("Please fill in all fields.", "failure")
        return render_template("auth/resetPassword.html", token=token)

    if password != password_two:
        flash("Passwords do not match.", "failure")
        return render_template("auth/resetPassword.html", token=token)

    with sqlalchemy_db.engine.connect() as conn:
        conn.execute(
            text(
                "UPDATE Utilisateur SET mot_de_passe = :pw WHERE id_user = :id"
            ).bindparams(pw=_hash_password(password), id=user_id)
        )
        conn.commit()

    return redirect(url_for("auth.login"))
