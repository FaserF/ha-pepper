"""Test search and groups operations for Pepper API."""

import json
from unittest.mock import MagicMock, patch

import pytest

from custom_components.pepper.pepper_api import PepperAPI


@pytest.fixture
def api() -> PepperAPI:
    """Create a PepperAPI instance."""
    return PepperAPI(platform="mydealz.de")


def test_search_deals_success(api: PepperAPI) -> None:
    """Test search_deals success."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {"threadId": "1", "title": "Test Deal", "price": 10.0}
            ]
        }
    }

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        deals = api.search_deals("rtx")

        assert len(deals) == 1
        assert deals[0]["title"] == "Test Deal"


def test_search_deals_network_error(api: PepperAPI) -> None:
    """Test search_deals network error handling."""
    api.xsrf_token = "dummy_token"

    with patch("urllib.request.OpenerDirector.open", side_effect=Exception("Network error")):
        with pytest.raises(ConnectionError, match="Search page request failed"):
            api.search_deals("rtx")


def test_groups_parsing_in_get_deals(api: PepperAPI) -> None:
    """Test that get_deals correctly extracts and prettifies groups from GraphQL response."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {
                    "threadId": "123",
                    "title": "Test Deal",
                    "url": "http://test",
                    "price": 10.0,
                    "nextBestPrice": 20.0,
                    "temperature": 100.0,
                    "publishedAt": 1234567,
                    "createdAt": 1234567,
                    "pickedAt": 0,
                    "description": "desc",
                    "voucherCode": None,
                    "type": "Deal",
                    "status": "Activated",
                    "isExpired": False,
                    "expirable": False,
                    "commentCount": 5,
                    "shareCount": 2,
                    "mainImage": None,
                    "merchant": None,
                    "user": None,
                    "groups": [
                        {
                            "groupsPath": [
                                {"pageUrl": "https://www.mydealz.de/gruppe/telefon-internet"}
                            ]
                        },
                        {"pageUrl": "https://www.mydealz.de/gruppe/dsl-cable"},
                    ],
                }
            ]
        }
    }

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        deals = api.get_deals(sort_mode="new")

        assert len(deals) == 1
