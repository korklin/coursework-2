import builtins
from typing import List, Optional, Tuple
from unittest.mock import MagicMock, Mock, patch

import pytest

from src import utils
from src.API_class import HeadHunterAPI
from src.vacancy import Vacancy


@patch("requests.get")
def test_headhunterapi_get_vacancies(mock_get: MagicMock) -> None:
    """Проверка, что данные, полученные от API правильно обрабатываются."""
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {
        "items": [
            {
                "name": "Dev",
                "alternate_url": "http://hh/v/1",
                "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
            }
        ],
        "pages": 1,
    }
    mock_get.return_value = fake_response

    api = HeadHunterAPI(per_page=1)
    items = api.get_vacancies("Python", pages=1)
    assert len(items) == 1
    assert items[0]["name"] == "Dev"


def test_print_vacancies_empty(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверка пустого списка вакансий."""
    utils.print_vacancies([])
    out = capsys.readouterr().out
    assert "Вакансий не найдено." in out


def test_print_vacancies_with_data(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверка корректности вывода данных вакансии в консоль."""
    v = Vacancy(
        "Python Dev",
        "http://hh/1",
        salary_from=100000,
        salary_to=150000,
        currency="RUB",
        employer="TestCorp",
    )
    utils.print_vacancies([v])
    out = capsys.readouterr().out
    assert "Python Dev" in out
    assert "TestCorp" in out
    assert "RUB" in out


def run_menu(
    monkeypatch: pytest.MonkeyPatch,
    inputs: List[str],
    saver_mock: Optional[MagicMock] = None,
    api_mock: Optional[MagicMock] = None,
) -> Tuple[MagicMock, MagicMock]:
    """Проверка запуска интерактивного меню."""
    input_iter = iter(inputs)
    monkeypatch.setattr(builtins, "input", lambda _: next(input_iter))

    with patch(
        "src.utils.HeadHunterAPI", return_value=api_mock or MagicMock()
    ) as api_cls, patch(
        "src.utils.JSONSaver", return_value=saver_mock or MagicMock()
    ) as saver_cls:
        utils.user_interaction()
        return saver_cls.return_value, api_cls.return_value


def test_menu_exit(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Проверка выхода из меню."""
    run_menu(monkeypatch, ["0"])
    out = capsys.readouterr().out
    assert "Выход." in out


def test_menu_search_and_save(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверка поиска и сохранения списка вакансий."""
    saver = MagicMock()
    api = MagicMock()
    api.get_vacancies.return_value = [{"name": "Dev", "alternate_url": "http://a"}]

    run_menu(monkeypatch, ["1", "Python", "1", "0"], saver_mock=saver, api_mock=api)
    assert saver.add_vacancies.called


def test_menu_top_n(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверка вывода топ N вакансий."""
    saver = MagicMock()
    saver.get_vacancies.return_value = [
        Vacancy("A", "http://a", salary_from=1, salary_to=2, employer="E")
    ]

    run_menu(monkeypatch, ["2", "3", "0"], saver_mock=saver)
    assert saver.get_vacancies.called


def test_menu_keyword(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверка поиска по ключевому слову."""
    saver = MagicMock()
    saver.get_vacancies.return_value = []
    run_menu(monkeypatch, ["3", "Python", "0"], saver_mock=saver)
    saver.get_vacancies.assert_called_with(keyword="Python")


def test_menu_delete(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Проверка, срабатывает ли удаление вакансий из сохраненного списка."""
    saver = MagicMock()
    saver.delete_vacancy.return_value = True
    run_menu(monkeypatch, ["4", "http://a", "0"], saver_mock=saver)
    assert saver.delete_vacancy.called


def test_menu_show_all(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверка вывода всех сохраненных вакансий."""
    saver = MagicMock()
    saver.delete_vacancy.return_value = [
        Vacancy("B", "http://b", salary_from=1, salary_to=1, employer="X")
    ]
    run_menu(monkeypatch, ["5", "0"], saver_mock=saver)
    assert saver.get_vacancies.called
