"""Tests for Pepper API client user profile, search, groups, and edge cases."""

import json
from unittest.mock import MagicMock, patch

import pytest

from custom_components.pepper.pepper_api import PepperAPI, PepperAuthError


@pytest.fixture
def api() -> PepperAPI:
    """Create a PepperAPI instance."""
    return PepperAPI(platform="mydealz.de")


@pytest.fixture
def api_with_auth() -> PepperAPI:
    """Create a PepperAPI instance with credentials."""
    return PepperAPI(platform="mydealz.de", username="FaserF", password="secret")


def test_get_user_profile_new_fields(api: PepperAPI) -> None:
    """Test fetching logged-in user profile with updated API schema fields."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "me": {
                "userId": "249802",
                "username": "FaserF",
                "email": "seitzf1@yahoo.de",
                "createdAt": 1390000000,
                "threadCount": 66,
                "commentCount": 1803,
                "avatar": {
                    "path": "users/raw/default",
                    "name": "249802_1",
                },
                "badges": [
                    {"badgeId": "gold_badge"},
                ],
            }
        }
    }

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        profile = api.get_user_profile()

        assert profile["userId"] == "249802"
        assert profile["username"] == "FaserF"
        assert profile["email"] == "seitzf1@yahoo.de"
        assert profile["createdAt"] == 1390000000
        assert profile["threadCount"] == 66
        assert profile["commentCount"] == 1803
        assert profile["avatar"]["path"] == "users/raw/default"
        assert len(profile["badges"]) == 1


def test_get_user_profile_query_excludes_deprecated_fields(api: PepperAPI) -> None:
    """Test that get_user_profile query does not include obsolete schema fields."""
    api.xsrf_token = "dummy_token"
    captured_payload: dict = {}

    def mock_open_impl(req, timeout=None):
        nonlocal captured_payload
        captured_payload = json.loads(req.data.decode("utf-8"))
        res = MagicMock()
        res.__enter__.return_value = res
        res.read.return_value = json.dumps({"data": {"me": None}}).encode("utf-8")
        return res

    with patch("urllib.request.OpenerDirector.open", side_effect=mock_open_impl):
        api.get_user_profile()

    query_str = captured_payload.get("query", "")
    assert "karma" not in query_str
    assert "notificationUnreadCount" not in query_str
    assert "unreadConversationsCount" not in query_str


def test_get_user_profile_not_logged_in_returns_empty(api: PepperAPI) -> None:
    """Test get_user_profile returns empty dict when 'me' query returns null."""
    api.xsrf_token = "dummy_token"
    graphql_response = {
        "data": {
            "me": None,
        }
    }
    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        profile = api.get_user_profile()
        assert profile == {}


def test_search_deals_success(api: PepperAPI) -> None:
    """Test successful HTML scraping search fallback."""
    mock_html = """
    <html>
      <a class="cept-tt test-class" title="Sony PlayStation 5 Slim" href="https://www.mydealz.de/deals/ps5"></a>
      <a class="cept-tt test-class" title="Xbox Series X" href="https://www.mydealz.de/deals/xbox"></a>
    </html>
    """
    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = mock_html.encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        results = api.search_deals("gaming")

        assert len(results) == 2
        assert results[0]["title"] == "Sony PlayStation 5 Slim"
        assert results[0]["url"] == "https://www.mydealz.de/deals/ps5"
        assert results[1]["title"] == "Xbox Series X"
        assert results[1]["url"] == "https://www.mydealz.de/deals/xbox"


def test_search_deals_network_error(api: PepperAPI) -> None:
    """Test search handles page requests errors."""
    with patch(
        "urllib.request.OpenerDirector.open", side_effect=Exception("Network down")
    ):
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
                                {
                                    "pageUrl": "https://www.mydealz.de/gruppe/telefon-internet"
                                },
                                {"pageUrl": "https://www.mydealz.de/gruppe/dsl-cable"},
                            ]
                        }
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
        assert deals[0]["groups"] == ["Telefon Internet", "Dsl Cable"]


def test_login_auth_error_raises_pepper_auth_error(api_with_auth: PepperAPI) -> None:
    """Test that login raises PepperAuthError on invalid credentials error."""
    api_with_auth.xsrf_token = "dummy_token"
    graphql_response = {
        "errors": [{"message": "Invalid username or password"}],
        "data": None,
    }
    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        with pytest.raises(PepperAuthError, match="Authentication failed"):
            api_with_auth.login()


def test_get_deals_hot_mode_hottestWidget_null(api: PepperAPI) -> None:
    """Test get_deals handles null hottestWidget gracefully."""
    api.xsrf_token = "dummy_token"
    graphql_response = {
        "data": {
            "hottestWidget": None,
        }
    }
    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        deals = api.get_deals(sort_mode="hot")
        assert deals == []
