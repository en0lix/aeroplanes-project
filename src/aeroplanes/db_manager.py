"""
Модуль класса DBManager для работы с данными в БД.
"""

from typing import Any, Dict, List

import psycopg2

from .db import get_connection


class DBManager:
    """
    Класс для работы с данными о странах и самолётах в PostgreSQL.
    """

    def __init__(self) -> None:
        self.conn = get_connection()

    def _execute(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Выполняет запрос и возвращает результат в виде списка словарей.

        :param query: SQL-запрос
        :param params: параметры запроса
        """
        with self.conn.cursor() as cur:
            cur.execute(query, params)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]

    def get_countries_and_aeroplanes_count(self) -> List[Dict[str, Any]]:
        """
        Возвращает список всех стран и количество самолётов в их пространстве.

        :return: список словарей {country, aeroplanes_count}
        """
        query = """
        SELECT c.name AS country, COUNT(a.aeroplane_id) AS aeroplanes_count
        FROM countries c
        LEFT JOIN aeroplanes a ON a.country_id = c.country_id
        GROUP BY c.name
        ORDER BY aeroplanes_count DESC;
        """
        return self._execute(query)

    def get_all_aeroplanes(self) -> List[Dict[str, Any]]:
        """
        Возвращает список всех воздушных судов.

        :return: список словарей с полями callsign, velocity, altitude, on_ground, country
        """
        query = """
        SELECT a.callsign, a.velocity, a.altitude, a.on_ground, c.name AS country
        FROM aeroplanes a
        JOIN countries c ON a.country_id = c.country_id
        ORDER BY a.callsign;
        """
        return self._execute(query)

    def get_avg_speed(self) -> float:
        """
        Возвращает среднюю скорость по всем самолётам.

        :return: средняя скорость (0.0, если самолётов нет)
        """
        query = "SELECT AVG(velocity) AS avg_speed FROM aeroplanes WHERE velocity IS NOT NULL;"
        result = self._execute(query)
        if not result or result[0]["avg_speed"] is None:
            return 0.0
        return float(result[0]["avg_speed"])

    def get_aeroplanes_with_higher_speed(self) -> List[Dict[str, Any]]:
        """
        Возвращает список самолётов со скоростью выше средней.

        :return: список словарей с информацией о самолётах
        """
        query = """
        SELECT a.callsign, a.velocity, a.altitude, c.name AS country
        FROM aeroplanes a
        JOIN countries c ON a.country_id = c.country_id
        WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL)
        ORDER BY a.velocity DESC;
        """
        return self._execute(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Возвращает самолёты, в позывном которых есть переданные символы.

        :param keyword: подстрока для поиска (например, 'ACA')
        :return: список словарей с информацией о самолётах
        """
        query = """
        SELECT a.callsign, a.velocity, a.altitude, c.name AS country
        FROM aeroplanes a
        JOIN countries c ON a.country_id = c.country_id
        WHERE a.callsign ILIKE %s
        ORDER BY a.callsign;
        """
        return self._execute(query, (f"%{keyword}%",))

    def close(self) -> None:
        """Закрывает соединение с БД."""
        self.conn.close()