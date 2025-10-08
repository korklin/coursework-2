import abc
import json
import os
from typing import Any, Dict, List, cast

from src.vacancy import Vacancy

# Абстрактный класс для сохранения


class SaveBase(abc.ABC):
    @abc.abstractmethod
    def add_vacancy(self, vacancy: Vacancy) -> None:
        pass

    @abc.abstractmethod
    def add_vacancies(self, vacancies: List[Vacancy]) -> None:
        pass

    @abc.abstractmethod
    def get_vacancies(self, **criteria: Any) -> List[Vacancy]:
        pass

    @abc.abstractmethod
    def delete_vacancy(self, identifier: Any) -> bool:
        pass

    # Заглушки для возможной интеграции с БД
    def connect(self) -> None:
        raise NotImplementedError("Метод заглушка для возможной БД")

    def close(self) -> None:
        raise NotImplementedError("Метод заглушка для возможной БД")


# Реализация сохранения в JSON


class JSONSaver(SaveBase):
    def __init__(self, filename: str = "vacancies.json"):
        self.filename = filename
        if not os.path.exists(self.filename):
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    def _load_raw(self) -> List[Dict[str, Any]]:
        with open(self.filename, "r", encoding="utf-8") as f:
            data = json.load(f)
            return cast(List[Dict[str, Any]], data)

    def _save_raw(self, data: List[Dict[str, Any]]) -> None:
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_vacancy(self, vacancy: Vacancy) -> None:
        raw = self._load_raw()
        raw.append(vacancy.to_dict())
        self._save_raw(raw)

    def add_vacancies(self, vacancies: List[Vacancy]) -> None:
        raw = self._load_raw()
        raw.extend([v.to_dict() for v in vacancies])
        self._save_raw(raw)

    def get_vacancies(self, **criteria: Any) -> List[Vacancy]:
        """Критерии:
        - keyword: строка для поиска в title/description/employer
        - min_salary: минимальная средняя зарплата
        - max_salary: максимальная средняя зарплата
        - top_n: вернуть топ N по зарплате
        """
        raw = self._load_raw()
        vacancies = [Vacancy.from_dict(r) for r in raw]
        keyword = criteria.get("keyword")
        if keyword:
            kw = keyword.lower()
            vacancies = [
                v
                for v in vacancies
                if kw in v.title.lower()
                or kw in v.description.lower()
                or kw in v.employer.lower()
            ]

        min_salary = criteria.get("min_salary")
        if min_salary is not None:
            vacancies = [
                v for v in vacancies if v.salary_average() >= float(min_salary)
            ]

        max_salary = criteria.get("max_salary")
        if max_salary is not None:
            vacancies = [
                v for v in vacancies if v.salary_average() <= float(max_salary)
            ]

        # сортируем по убыванию средней зарплаты
        vacancies.sort(key=lambda v: v.salary_average(), reverse=True)

        top_n = criteria.get("top_n")
        if top_n is not None:
            try:
                n = int(top_n)
                return vacancies[:n]
            except (ValueError, TypeError):
                pass
        return vacancies

    def delete_vacancy(self, identifier: Any) -> bool:
        """Удаление по ссылке (url) или по точному title. Возвращает True, если удалено."""
        raw = self._load_raw()
        new_raw = [
            r
            for r in raw
            if not (r.get("url") == identifier or r.get("title") == identifier)
        ]
        if len(new_raw) == len(raw):
            return False
        self._save_raw(new_raw)
        return True
