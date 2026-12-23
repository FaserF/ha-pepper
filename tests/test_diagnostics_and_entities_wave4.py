"""Wave 4 tests for Pepper diagnostics, entity base, and sensor setup."""

from __future__ import annotations

import math
from unittest.mock import MagicMock

import pytest

from custom_components.pepper import const, diagnostics


def test_to_json_safe_variants() -> None:
    assert diagnostics._to_json_safe(True) is True
    assert diagnostics._to_json_safe(None) is None
    assert diagnostics._to_json_safe(42) == 42
    assert diagnostics._to_json_safe(math.nan) == "nan"
    assert diagnostics._to_json_safe(math.inf) == "inf"
    assert diagnostics._to_json_safe(3.14) == 3.14
    assert diagnostics._to_json_safe([1, (2, 3)]) == [1, [2, 3]]

    class _Box:
        def __init__(self) -> None:
            self.x = 7

    assert diagnostics._to_json_safe(_Box()) == {"x": 7}


@pytest.mark.asyncio
async def test_diagnostics_redacts_and_handles_missing_coordinator(monkeypatch) -> None:
    monkeypatch.setattr(
        diagnostics,
        "async_redact_data",
        lambda data, keys: {
            k: ("[REDACTED]" if k in keys else v) for k, v in data.items()
        },
    )
    entry = MagicMock()
    entry.entry_id = "p1"
    entry.data = {
        const.CONF_USERNAME: "alice",
        const.CONF_PASSWORD: "secret",
        "platform": "mydealz.de",
    }
    entry.options = {"xsrf_token": "tok"}

    hass_missing = MagicMock()
    hass_missing.data = {}
    assert await diagnostics.async_get_config_entry_diagnostics(
        hass_missing, entry
    ) == {"error": "Coordinator not found"}

    coord = MagicMock()
    coord.last_update_success = True
    coord.data = {
        "deals": [{}, {}],
        "freebies": [{}],
        "vouchers": [],
        "profile": {"username": "alice", "id": 123},
    }
    hass = MagicMock()
    hass.data = {const.DOMAIN: {"p1": coord}}
    res = await diagnostics.async_get_config_entry_diagnostics(hass, entry)
    assert res["config_entry"][const.CONF_PASSWORD] == "[REDACTED]"
    assert res["options"]["xsrf_token"] == "[REDACTED]"
    assert res["coordinator_data"]["deals_count"] == 2
    assert res["coordinator_data"]["profile"]["username"] == "[REDACTED]"
