"""Test authentication-related functions for Pepper API."""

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


def test_fetch_session_success(api: PepperAPI) -> None:
    """Test fetching session successfully."""
    mock_cookie = MagicMock()
    mock_cookie.name = "xsrf_t"
    mock_cookie.value = '"test_token"'

    with (
        patch.object(api, "_cookie_jar", [mock_cookie]),
        patch("urllib.request.OpenerDirector.open") as mock_open,
    ):
        mock_response = MagicMock()
        mock_response.read.return_value = b"<html></html>"
        mock_open.return_value.__enter__.return_value = mock_response

        api.fetch_session()

        assert api.xsrf_token == "test_token"


def test_fetch_session_failure(api: PepperAPI) -> None:
    """Test fetching session error handling."""
    with patch(
        "urllib.request.OpenerDirector.open", side_effect=Exception("Network error")
    ):
        with pytest.raises(ConnectionError):
            api.fetch_session()


def test_login_auth_error_raises_pepper_auth_error(api_with_auth: PepperAPI) -> None:
    """Test that login raises PepperAuthError on auth failure."""
    api_with_auth.xsrf_token = "dummy_token"

    with patch("urllib.request.OpenerDirector.open") as mock_open:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"errors": [{"message": "Authentication failed"}]})
        mock_open.return_value.__enter__.return_value = mock_response

        with pytest.raises(PepperAuthError):
            api_with_auth.login()
