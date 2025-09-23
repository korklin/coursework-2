from typing import Any, Dict, List
from unittest.mock import Mock, patch

from src.API_class import HeadHunterAPI


@patch("requests.get")
def test_headhunterapi_get_vacancies(mock_get: Mock) -> None:
    fake_response: Mock = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {
        "items": [
            {
                "name": "Dev",
                "alternate_url": "http://hh/v/1",
                "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
                "employer": {"name": "TestCompany"},
            }
        ],
        "pages": 1,
    }
    mock_get.return_value = fake_response

    api: HeadHunterAPI = HeadHunterAPI(per_page=1)
    items: List[Dict[str, Any]] = api.get_vacancies("Python", pages=1)

    assert len(items) == 1
    assert items[0]["name"] == "Dev"
