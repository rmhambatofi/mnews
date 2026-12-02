"""Les tables MySQL doivent être créées en utf8mb4 pour conserver les emojis."""
from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateTable

from mnews.db import Base, database_url


def test_toutes_les_tables_sont_creees_en_utf8mb4():
    assert Base.metadata.sorted_tables
    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=mysql.dialect()))
        assert "CHARSET=utf8mb4" in ddl, table.name
        assert "COLLATE utf8mb4_unicode_ci" in ddl, table.name


def test_les_contraintes_d_unicite_sont_conservees():
    ddl = str(CreateTable(Base.metadata.tables["items"]).compile(dialect=mysql.dialect()))
    assert "uq_items_url_hash" in ddl


def test_url_mysql_sans_charset_recoit_utf8mb4():
    url = database_url("mysql+pymysql://u:p@localhost/db")
    assert url.query["charset"] == "utf8mb4"


def test_charset_explicite_est_respecte():
    url = database_url("mysql+pymysql://u:p@localhost/db?charset=utf8")
    assert url.query["charset"] == "utf8"


def test_url_sqlite_inchangee():
    assert "charset" not in database_url("sqlite:///tmp/x.db").query
