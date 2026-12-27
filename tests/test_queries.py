"""Test GraphQL queries and deals operations for Pepper API."""

import json
from unittest.mock import MagicMock, patch

import pytest

from custom_components.pepper.pepper_api import PepperAPI


@pytest.fixture
def api() -> PepperAPI:
    """Create a PepperAPI instance."""
    return PepperAPI(platform="mydealz.de")


def test_get_deals_new_mode_full_fields(api: PepperAPI) -> None:
    """Test get_deals new mode with full fields."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {
                    "threadId": "12345",
                    "title": "Test Title",
                    "url": "https://www.mydealz.de/deals/test-deal",
                    "price": 19.99,
                    "nextBestPrice": 29.99,
                    "temperature": 120.5,
                    "publishedAt": 1700000000,
                    "createdAt": 1699999900,
                    "pickedAt": 1700000100,
                    "description": "Deal description text",
                    "voucherCode": "SAVE10",
                    "type": "Deal",
                    "status": "Activated",
                    "isExpired": False,
                    "expirable": True,
                    "commentCount": 5,
                    "shareCount": 12,
                    "mainImage": {"path": "images/deals", "name": "deal123"},
                    "merchant": {
                        "merchantId": "99",
                        "merchantName": "Amazon",
                        "merchantPageUrl": "https://www.mydealz.de/händler/amazon",
                        "merchantUrlName": "amazon",
                    },
                    "user": {
                        "userId": "1001",
                        "username": "TestUser",
                    },
                    "groups": [
                        {
                            "groupsPath": [
                                {"pageUrl": "https://www.mydealz.de/gruppe/gaming"}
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

        deals = api.get_deals(sort_mode="hot")

        assert len(deals) == 1
        assert deals[0]["title"] == "Hottest Title"
        assert deals[0]["temperature"] == 500.0


def test_get_deals_hot_mode(api: PepperAPI) -> None:
    """Test get_deals hot mode."""
    api.xsrf_token = "dummy_token"

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"data": {"threads": []}}).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        deals = api.get_deals(sort_mode="hot")

        assert len(deals) == 0


def test_get_deals_no_merchant(api: PepperAPI) -> None:
    """Test get_deals when merchant is None."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {
                    "threadId": "1",
                    "user": None,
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
        assert deals[0]["merchant"] is None
        assert deals[0]["merchant_id"] is None


def test_get_deals_no_user(api: PepperAPI) -> None:
    """Test get_deals fallback when user is missing or None."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {
                    "threadId": "1",
                    "user": None,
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
        assert deals[0]["submitter"] is None
        assert deals[0]["submitter_id"] is None


def test_get_deals_freebies_filter(api: PepperAPI) -> None:
    """Test client-side filtering for freebies."""
    api.xsrf_token = "dummy_token"

    graphql_response = {
        "data": {
            "threads": [
                {"threadId": "1", "price": 0.0, "type": "Deal"},
                {"threadId": "2", "price": 10.0, "type": "Freebie"},
                {"threadId": "3", "price": 10.0, "type": "Deal"},
            ]
        }
    }

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(graphql_response).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        deals = api.get_deals(sort_mode="new")

        # Should only return Deals, not Freebies
        assert len(deals) == 2
        assert all(d["type"] == "Deal" for d in deals)


def test_get_deals_voucher_code_field_name(api: PepperAPI) -> None:
    """Test that GraphQL query uses the correct voucherCode field name."""
    api.xsrf_token = "dummy_token"

    captured_payload: dict = {}

    def mock_open_impl(req, timeout=None):
        nonlocal captured_payload
        captured_payload = json.loads(req.data.decode("utf-8"))
        res = MagicMock()
        res.__enter__.return_value = res
        res.read.return_value = json.dumps({"data": {"threads": []}}).encode("utf-8")
        return res

    with patch("urllib.request.OpenerDirector.open", side_effect=mock_open_impl):
        api.get_deals(sort_mode="new")

    # Verify the query uses 'voucherCode' (not deprecated fields)
    assert "voucherCode" in captured_payload.get("query", "")


def test_get_user_profile(api: PepperAPI) -> None:
    """Test get_user_profile returns expected fields."""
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

    # Verify deprecated fields are excluded
    query = captured_payload.get("query", "")
    assert "birthday" not in query
    assert "location" not in query


def test_get_user_profile_not_logged_in_returns_empty(api: PepperAPI) -> None:
    """Test that get_user_profile returns empty when not logged in."""
    api.xsrf_token = "dummy_token"

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"data": {"me": None}}).encode("utf-8")
        mock_open.return_value.__enter__.return_value = mock_response

        profile = api.get_user_profile()

        assert profile == {}
