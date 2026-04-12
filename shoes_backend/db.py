from sqlalchemy import text


def get_connection(g):
    from shoes_backend import sqlalchemy_db

    if "db" not in g:
        g.db = sqlalchemy_db.engine.connect()
    return g.db


def close_connection(g, e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
