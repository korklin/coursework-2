import abc
from typing import Any, Dict, List, Optional, cast

import requests


# Абстрактный класс для API
class JobAPI(abc.ABC):
    @abc.abstractmethod
    def get_vacancies(self, query: str, pages: int = 1) -> List[Dict[str, Any]]:
        """Должен вернуть список словарей."""
        raise NotImplementedError


# Класс для HeadHunter
class HeadHunterAPI(JobAPI):
    def __init__(
        self, per_page: int = 20, area: Optional[int] = None, timeout: int = 10
    ):
        self.base_url = "https://api.hh.ru/vacancies"
        self.per_page = per_page
        self.area = area
        self.timeout = timeout

    def get_vacancies(self, query: str, pages: int = 1) -> List[Dict[str, Any]]:
        """Получает вакансии с hh.ru.
        Если при запросе происходит ошибка.ю возвращает пустой список -
        вызывающий код может обработать это и/или прочитать локальный файл.
        """
        results: List[Dict[str, Any]] = []
        headers = {"User-Agent": "hh_course_project/1.0 (+https://example.com)"}
        for page in range(pages):
            params = cast(dict, {"text": query, "page": page, "per_page": self.per_page})
            if self.area is not None:
                params["area"] = self.area
            try:
                resp = requests.get(
                    self.base_url, params=params, headers=headers, timeout=self.timeout
                )
                resp.raise_for_status()
                data = resp.json()
                items = data.get("items") or []
                results.extend(items)
                if page >= data.get("pages", 0) - 1:
                    break
            except requests.RequestException:
                break
        return results
