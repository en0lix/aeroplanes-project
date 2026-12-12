"""
Модуль подключения к PostgreSQL и создания таблиц.
"""

import os

import psycopg2
from psycopg2.extensions import connection as Connection


def get_connection() -> Connection:
    """
    Возвращает подключение к PostgreSQL.

    Параметры берутся из переменных окружения:
    DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT.
    """
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "aeroplanes"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )


CREATE_COUNTRIES_TABLE = """
CREATE TABLE IF NOT EXISTS countries (
    country_id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);
"""

CREATE_AEROPLANES_TABLE = """
CREATE TABLE IF NOT EXISTS aeroplanes (
    aeroplane_id SERIAL PRIMARY KEY,
    country_id INTEGER NOT NULL REFERENCES countries(country_id) ON DELETE CASCADE,
    callsign VARCHAR(20),
    velocity REAL,
    altitude REAL,
    on_ground BOOLEAN
);
"""


def create_tables(conn: Connection) -> None:
    """Создаёт таблицы countries и aeroplanes."""
    with conn.cursor() as cur:
        cur.execute(CREATE_COUNTRIES_TABLE)
        cur.execute(CREATE_AEROPLANES_TABLE)
    conn.commit()