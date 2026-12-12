"""
Точка входа: загрузка данных о самолётах в PostgreSQL.
"""

import logging

from .api import NominatimAPI, OpenSkyAPI
from .db import create_tables, get_connection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

COUNTRIES = [
    "Spain",
    "France",
    "Germany",
    "Italy",
    "United Kingdom",
    "Poland",
    "Sweden",
    "Norway",
    "Finland",
    "Netherlands",
    "Belgium",
    "Austria",
]


def load_data() -> None:
    """Загружает данные о странах и самолётах в БД."""
    nominatim = NominatimAPI()
    opensky = OpenSkyAPI()
    conn = get_connection()
    create_tables(conn)

    for country in COUNTRIES:
        try:
            bbox = nominatim.get_boundingbox(country)
            states = opensky.get_aeroplanes(bbox)
        except (RuntimeError, ValueError) as e:
            logger.warning(f"Пропускаем {country}: {e}")
            continue

        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO countries (name) VALUES (%s) "
                "ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name "
                "RETURNING country_id;",
                (country,),
            )
            country_id = cur.fetchone()[0]

            for state in states:
                callsign = (state[1] or "").strip() or None
                velocity = state[9]
                altitude = state[7]
                on_ground = state[8]
                cur.execute(
                    "INSERT INTO aeroplanes "
                    "(country_id, callsign, velocity, altitude, on_ground) "
                    "VALUES (%s, %s, %s, %s, %s);",
                    (country_id, callsign, velocity, altitude, on_ground),
                )

        conn.commit()
        logger.info(f"{country}: загружено {len(states)} самолётов")

    conn.close()


if __name__ == "__main__":
    load_data()