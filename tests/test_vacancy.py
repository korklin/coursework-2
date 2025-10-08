from typing import Any, Dict, List

from src.vacancy import Vacancy


def test_vacancy_salary_and_comparison() -> None:
    v1 = Vacancy("A", "http://a", salary_from=100000, salary_to=150000)
    v2 = Vacancy("B", "http://b", salary_from=None, salary_to=None)
    assert v1 > v2
    assert v2.salary_average() == 0


def test_vacancy_dict_roundtrip() -> None:
    d = {"title": "X", "url": "u", "salary_from": 50000}
    v = Vacancy.from_dict(d)
    assert v.title == "X"
    assert v.salary_from == 50000
    assert "title" in v.to_dict()


def test_vacancy_cast_to_object_list() -> None:
    data: List[Dict[str, Any]] = [
        {
            "name": "Python Dev",
            "alternate_url": "http://hh/v/123",
            "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
            "employer": {"name": "TestCompany"},
        }
    ]
    vacancies: List[Vacancy] = Vacancy.cast_to_object_list(data)
    assert len(vacancies) == 1
    assert vacancies[0].title == "Python Dev"
