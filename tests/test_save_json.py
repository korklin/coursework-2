from pathlib import Path

from src.save_json import JSONSaver
from src.vacancy import Vacancy


def test_jsonsaver_add_and_get(tmp_path: Path) -> None:
    f = tmp_path / "test.json"
    saver = JSONSaver(str(f))
    v = Vacancy("T", "http://t", salary_from=100)
    saver.add_vacancy(v)
    res = saver.get_vacancies()
    assert len(res) == 1
    assert res[0].title == "T"


def test_jsonsaver_delete(tmp_path: Path) -> None:
    f = tmp_path / "test.json"
    saver = JSONSaver(str(f))
    v = Vacancy("T2", "http://t2")
    saver.add_vacancy(v)
    ok = saver.delete_vacancy("http://t2")
    assert ok
    assert len(saver.get_vacancies()) == 0
