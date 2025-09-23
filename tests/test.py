import pytest
from unittest.mock import patch, Mock

from src.API_class import HeadHunterAPI
from src.save_json import JSONSaver
from src.vacancy import Vacancy


def test_vacancy_salary_and_comparison():
    v1 = Vacancy("A", "http://a", salary_from=100000, salary_to=150000)
    v2 = Vacancy("B", "http://b", salary_from=None, salary_to=None)
    assert v1 > v2
    assert v2.salary_average() == 0

def test_vacancy_dict_roundtrip():
    d = {"title": "X", "url": "u", "salary_from": 50000}
    v = Vacancy.from_dict(d)
    assert v.title == "X"
    assert v.salary_from == 50000
    assert "title" in v.to_dict()

def test_jsonsaver_add_and_get(tmp_path):
    f = tmp_path / "test.json"
    saver = JSONSaver(str(f))
    v = Vacancy("T", "http://t", salary_from=100)
    saver.add_vacancy(v)
    res = saver.get_vacancies()
    assert len(res) == 1
    assert res[0].title == "T"

def test_jsonsaver_delete(tmp_path):
    f = tmp_path / "test.json"
    saver = JSONSaver(str(f))
    v =Vacancy("T2", "http://t2")
    saver.add_vacancy(v)
    ok = saver.delete_vacancy("http://t2")
    assert ok
    assert len(saver.get_vacancies()) == 0

@patch("requests.get")
def test_headhunterapi_get_vacancies(mock_get):
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"items": [{"name": "Dev", "alternate_url": "http://hh/v/1",
                                                  "salary": {"from": 100000, "to": 150000, "currency": "RUR"}}],
                                       "pages": 1}
    mock_get.return_value = fake_response

    api = HeadHunterAPI(per_page=1)
    items = api.get_vacancies("Python", pages=1)
    assert len(items) == 1
    assert items[0]["name"] == "Dev"