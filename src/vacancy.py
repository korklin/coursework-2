from dataclasses import dataclass
from typing import Any, Dict, List, Optional


# Класс для вакансий


@dataclass
class Vacancy:
    """Класс вакансии.
    Атрибуты (минимум 4):
    - title: название вакансии
    - url: ссылка на вакансию
    - salaru_from: минимальная зарплата (int, 0 если не указана)
    - salary_to: максимальная зарплата (int, 0 если не указана)
    - currency: валюта или 'Не указана'
    - description: краткое описание
    - employer: название компании
    - area: регион/город
    Реализовано сравнение вакансий по средней зарплате.
    """

    title: str
    url: str
    salary_from: Optional[int] = None
    salary_to: Optional[int] = None
    currency: str = "Не указана"
    description: str = ""
    employer: str = ""
    area: str = ""

    def __post_init__(self) -> None:
        # Валидация: приводим зарплаты к int и нормализуем отсутствие
        try:
            if self.salary_from is None:
                self.salary_from = 0
            if self.salary_to is None:
                self.salary_to = 0
            self.salary_from = int(self.salary_from)
            self.salary_too = int(self.salary_to)
        except (ValueError, TypeError):
            self.salary_from = 0
            self.salary_to = 0

        if not self.currency:
            self.currency = "Не указана"

        self.title = str(self.title).strip()
        self.url = str(self.url).strip()
        self.description = str(self.description).strip()
        self.employer = str(self.employer).strip()
        self.area = str(self.area).strip()

    def salary_average(self) -> float:
        """Средняя зарплата. Если ни одна из границ не указана - возвращает 0."""
        if self.salary_from is not None and self.salary_from > 0:
            if self.salary_to is not None and self.salary_to > 0:
                return (self.salary_from + self.salary_to) / 2
            return float(self.salary_from)
        if self.salary_to is not None and self.salary_to > 0:
            return float(self.salary_to)
        return 0.0

    # Операторы сравнения по средней зарплате
    def __lt__(self, other: "Vacancy") -> bool:
        return self.salary_average() < other.salary_average()

    def __gt__(self, other: "Vacancy") -> bool:
        return self.salary_average() > other.salary_average()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary_average() == other.salary_average()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "salary_from": self.salary_from,
            "salary_to": self.salary_to,
            "currency": self.currency,
            "description": self.description,
            "employer": self.employer,
            "area": self.area,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        return cls(
            title=data.get("title", ""),
            url=data.get("url", ""),
            salary_from=int(data.get("salary_from") or 0),
            salary_to=int(data.get("salary_to") or 0),
            currency=data.get("currency", "Не указана"),
            description=data.get("description", ""),
            employer=data.get("employer", ""),
            area=data.get("area", ""),
        )

    @classmethod
    def from_hh_json(cls, item: Dict[str, Any]) -> "Vacancy":
        """Преобразование структуры hh.ru -> Vacancy."""

        title = item.get("name") or item.get("title") or ""
        url = item.get("alternative_url") or item.get("url") or ""
        salary = item.get("salary")
        salary_from = 0
        salary_to = 0
        currency = "Не указана"
        if salary:
            sf = salary.get("from")
            st = salary.get("to")
            if sf is not None:
                try:
                    salary_from = int(sf)
                except (ValueError, TypeError):
                    salary_from = 0
            if st is not None:
                try:
                    salary_to = int(st)
                except (ValueError, TypeError):
                    salary_to = 0
            currency = salary.get("currency") or "Не указана"

        description = (
            item.get("snippet", {}).get("responsibility")
            or item.get("snippet", {}).get("requirement")
            or ""
        )
        employer = (item.get("employer") or {}).get("name", "")
        area = (item.get("area") or {}).get("name", "")

        return cls(
            title=title,
            url=url,
            salary_from=salary_from,
            salary_to=salary_to,
            currency=currency,
            description=description,
            employer=employer,
            area=area,
        )

    @staticmethod
    def cast_to_object_list(items: List[Dict[str, Any]]) -> List["Vacancy"]:
        """Преобразует список JSON-объектов (как от hh API) в список Vacancy."""
        return [Vacancy.from_hh_json(it) for it in items]
