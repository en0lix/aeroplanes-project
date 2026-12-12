"""
Модуль для работы с API Nominatim и OpenSky.
"""

import logging
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


class BaseAPI:
    """Базовый класс для работы с HTTP API."""

    def __init__(self, timeout: int = 30) -> None:
        self.timeout = timeout

    def _get(
        self, url: str, params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Выполняет GET-запрос и возвращает JSON.

        :param url: адрес запроса
        :param params: параметры запроса
        :return: распарсенный JSON
        :raises RuntimeError: если статус ответа не 200
        """
        response = requests.get(url, params=params, timeout=self.timeout)
        if response.status_code != 200:
            raise RuntimeError(
                f"Ошибка запроса к {url}: {response.status_code}"
            )
        return response.json()


class NominatimAPI(BaseAPI):
    """Клиент API Nominatim для получения координат стран."""

    URL = "https://nominatim.openstreetmap.org/search"

    def get_boundingbox(self, country: str) -> List[float]:
        """
        Возвращает boundingbox страны: [south, north, west, east].

        :param country: название страны на английском
        :raises ValueError: если страна не найдена
        """
        params = {"q": country, "format": "json", "limit": 1}
        data = self._get(self.URL, params=params)
        if not data:
            raise ValueError(f"Страна не найдена: {country}")
        return [float(x) for x in data[0]["boundingbox"]]


class OpenSkyAPI(BaseAPI):
    """Клиент API OpenSky для получения самолётов."""

    URL = "https://opensky-network.org/api/states/all"

    def get_aeroplanes(
        self, bbox: List[float]
    ) -> List[List[Any]]:
        """
        Возвращает список состояний самолётов в заданном boundingbox.

        :param bbox: [south, north, west, east]
        :return: список состояний (списки из OpenSky)
        """
        south, north, west, east = bbox
        params = {
            "lamin": south,
            "lamax": north,
            "lomin": west,
            "lomax": east,
        }
        data = self._get(self.URL, params=params)
        return data.get("states") or []