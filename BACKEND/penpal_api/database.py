"""Database: MySQL access with one connection per HTTP request."""
import logging
from contextlib import contextmanager

import mysql.connector
from flask import g

log = logging.getLogger(__name__)


class Database:
    def __init__(self, config):
        self.config = config

    def init_app(self, app):
        app.teardown_appcontext(self._close)

    # Connections ------------------------------------------------------------

    def _connect(self):
        return mysql.connector.connect(**self.config.connect_args(), autocommit=True)

    @property
    def connection(self):
        """This request's connection, opened on first use."""
        if "db" not in g:
            g.db = self._connect()
        return g.db

    @staticmethod
    def _close(_exception):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    # Queries ----------------------------------------------------------------

    def fetch_all(self, sql, params=()):
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return cursor.fetchall()
        finally:
            cursor.close()

    def fetch_one(self, sql, params=()):
        rows = self.fetch_all(sql, params)
        return rows[0] if rows else None

    def fetch_column(self, sql, params=()):
        """First column of every row, as a list."""
        return [next(iter(row.values())) for row in self.fetch_all(sql, params)]

    def execute(self, sql, params=()):
        """Run an INSERT/UPDATE/DELETE. Returns (rows affected, last insert id)."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.rowcount, cursor.lastrowid
        finally:
            cursor.close()

    def execute_many(self, sql, rows):
        if not rows:
            return
        cursor = self.connection.cursor()
        try:
            cursor.executemany(sql, rows)
        finally:
            cursor.close()

    @contextmanager
    def transaction(self):
        """Statements inside this block are all saved, or none are."""
        connection = self.connection
        connection.start_transaction()
        try:
            yield
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    # Schema -----------------------------------------------------------------

    def ensure_schema(self):
        """Upgrade a database imported from an older penpaldbaccount.sql.

        Runs at start-up, outside any request, so it also checks that MySQL is
        reachable and the database exists.
        """
        connection = self._connect()
        try:
            cursor = connection.cursor()
            columns = "SELECT COLUMN_TYPE FROM information_schema.COLUMNS " \
                      "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'users' AND COLUMN_NAME = %s"

            cursor.execute(columns, (self.config.name, "avatar"))
            if cursor.fetchone() is None:
                cursor.execute("ALTER TABLE users ADD COLUMN avatar VARCHAR(50) DEFAULT NULL")
                log.info("Added users.avatar column")

            cursor.execute(columns, (self.config.name, "gender"))
            gender_type = cursor.fetchone()[0]
            if isinstance(gender_type, bytes):
                gender_type = gender_type.decode()
            if "'Neutral'" not in gender_type:
                cursor.execute("ALTER TABLE users MODIFY gender "
                               "ENUM('Male','Female','Other','Neutral') DEFAULT NULL")
                log.info("Added 'Neutral' to users.gender")
            cursor.close()
        finally:
            connection.close()
