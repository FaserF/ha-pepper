"""Wave 4 coordinator tests for Pepper integration."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.pepper import coordinator as coord_mod
from custom_components.pepper.pepper_api import PepperAuthError


def _make_coord(
    api: MagicMock | None = None, limit: int = 2
) -> coord_mod.PepperDataUpdateCoordinator:
    hass = MagicMock()
    hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *a: fn(*a))
    fake_api = api or MagicMock(
        platform="mydealz.de", username="alice", _session_authenticated=True
    )
    with patch("homeassistant.helpers.storage.Store", return_value=MagicMock()):
        coord = coord_mod.PepperDataUpdateCoordinator(
            hass,
            fake_api,
            sort_mode="hot",
            update_interval_min=30,
            limit=limit,
            entry_id="p1",
        )
    coord.hass = hass
    coord.data = None
    coord.update_interval = timedelta(minutes=30)
    coord._store = MagicMock()
    coord._store.async_load = AsyncMock(return_value=None)
    coord._store.async_save = AsyncMock()
    return coord


@pytest.mark.asyncio
async def test_coordinator_reuses_fresh_cache() -> None:
    coord = _make_coord()
    now = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)
    cached_payload = {
        "deals": [{"id": "1"}],
        "freebies": [],
        "vouchers": [],
        "profile": None,
    }
    coord._store.async_load = AsyncMock(
        return_value={
            "data": cached_payload,
            "timestamp": (now - timedelta(minutes=5)).isoformat(),
        }
    )
    with (
        patch("homeassistant.util.dt.now", return_value=now),
        patch(
            "homeassistant.util.dt.parse_datetime", side_effect=datetime.fromisoformat
        ),
    ):
        res = await coord._async_update_data()
    assert res == cached_payload
    assert coord._first_refresh is False


@pytest.mark.asyncio
async def test_coordinator_live_fetch_slices_and_tracks_temp() -> None:
    api = MagicMock(
        platform="mydealz.de", username="alice", _session_authenticated=False
    )
    api.get_deals.side_effect = [
        [
            {"id": "1", "price": 0, "temperature": 150.0},
            {"id": "2", "price": 9.99, "temperature": 80.0},
            {"id": "3", "price": 19.99, "temperature": 40.0},
        ],
        [{"id": "v1", "type": "Voucher"}],
    ]
    api.get_user_profile.return_value = {"username": "alice"}
    api.search_deals.return_value = [{"id": "s1"}]

    coord = _make_coord(api=api, limit=2)
    coord._previous_deals = {"1": 100.0}
    coord.dynamic_search_query = "tv"

    with patch(
        "homeassistant.util.dt.now",
        return_value=datetime(2026, 12, 23, 12, 0, tzinfo=UTC),
    ):
        res = await coord._async_update_data()

    assert len(res["deals"]) == 2
    assert len(res["freebies"]) == 1
    assert len(res["vouchers"]) == 1
    assert res["deals"][0]["temp_change"] == 50.0
    assert res["profile"] == {"username": "alice"}
    assert coord.dynamic_search_results == [{"id": "s1"}]
    api.fetch_session.assert_called_once()
    coord._store.async_save.assert_awaited_once()


@pytest.mark.asyncio
async def test_coordinator_error_mapping(monkeypatch) -> None:
    monkeypatch.setattr(
        coord_mod,
        "ConfigEntryAuthFailed",
        type("ConfigEntryAuthFailed", (Exception,), {}),
    )
    monkeypatch.setattr(
        coord_mod, "UpdateFailed", type("UpdateFailed", (Exception,), {})
    )
    api = MagicMock(
        platform="mydealz.de", username="alice", _session_authenticated=True
    )
    api._refresh_homepage.side_effect = PepperAuthError("expired")
    coord = _make_coord(api=api)
    with pytest.raises(Exception, match="Authentication failed"):
        await coord._async_update_data()
    assert coord.last_error == "expired"

    api._refresh_homepage.side_effect = RuntimeError("timeout")
    coord._first_refresh = True
    with pytest.raises(Exception, match="timeout"):
        await coord._async_update_data()
