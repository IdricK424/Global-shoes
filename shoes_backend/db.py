import sqlalchemy
from sqlalchemy import create_engine, sql

from shoes_backend import db_configs


def get_db(db_name, user, password, host, port):
    db = 0  # return db
    # pass


def get_connection(db_name, g):
    g.db = get_db(
        db_name,
        db_configs["user"],
        db_configs["password"],
        db_configs["host"],
        db_configs["port"],
    )
