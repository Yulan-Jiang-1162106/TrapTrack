from __future__ import annotations

from flask import Flask, g
import psycopg2
import psycopg2.extras

# Database connection parameters (set by init_db)
connection_params: dict = {}


def init_db(
        app: Flask,
        user: str,
        password: str,
        host: str,
        database: str,
        port: int = 5432,
        autocommit: bool = True,
):
    """Sets up PostgresSQL connectivity for the specified Flask app."""
    connection_params["user"] = user
    connection_params["password"] = password
    connection_params["host"] = host
    connection_params["database"] = database
    connection_params["port"] = port
    connection_params["autocommit"] = autocommit

    # app.teardown_appcontext(close_db)


def get_db():
    """Gets a PostgresSQL connection for the current Flask request.

    A single connection is created per request and stored in flask.g.
    It is automatically closed at the end of the request by close_db().
    """
    if "db" not in g:
        conn = psycopg2.connect(
            user=connection_params["user"],
            password=connection_params["password"],
            host=connection_params["host"],
            dbname=connection_params["database"],
            port=connection_params["port"],
        )
        conn.autocommit = connection_params.get("autocommit", True)
        g.db = conn

    return g.db


def get_cursor():
    """Gets a new PostgresSQL RealDictCursor for the current request.

    Returns:
        psycopg2.extras.RealDictCursor
    """
    return get_db().cursor(cursor_factory=psycopg2.extras.RealDictCursor)


def close_db(exception=None):
    """Closes the PostgresSQL connection for the current request (if any)."""
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()