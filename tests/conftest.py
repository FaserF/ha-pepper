"""Pytest configuration with Python 3.15-compatible HA module stubs."""

from __future__ import annotations

import importlib.machinery
import sys
from unittest.mock import MagicMock

_STUB_MODULES = (
    "homeassistant",
    "homeassistant.const",
    "homeassistant.core",
    "homeassistant.config_entries",
    "homeassistant.exceptions",
    "homeassistant.helpers",
    "homeassistant.helpers.aiohttp_client",
    "homeassistant.helpers.config_validation",
    "homeassistant.helpers.device_registry",
    "homeassistant.helpers.entity",
    "homeassistant.helpers.entity_platform",
    "homeassistant.helpers.issue_registry",
    "homeassistant.helpers.service",
    "homeassistant.helpers.storage",
    "homeassistant.helpers.update_coordinator",
    "homeassistant.components",
    "homeassistant.components.binary_sensor",
    "homeassistant.components.diagnostics",
    "homeassistant.components.frontend",
    "homeassistant.components.http",
    "homeassistant.components.sensor",
    "homeassistant.util",
    "homeassistant.util.dt",
    "homeassistant.util.hass_dict",
    "voluptuous",
)

try:
    import homeassistant  # noqa: F401
except ImportError:
    for _mod_name in _STUB_MODULES:
        if _mod_name not in sys.modules:
            _m = MagicMock()
            _m.__spec__ = importlib.machinery.ModuleSpec(
                _mod_name, None, is_package=True
            )
            _m.__path__ = []
            sys.modules[_mod_name] = _m
        if "." in _mod_name:
            _parent_name, _child_name = _mod_name.rsplit(".", 1)
            if _parent_name in sys.modules:
                setattr(sys.modules[_parent_name], _child_name, sys.modules[_mod_name])

    class _MockDUC:
        def __init__(self, hass, logger, *, name="", update_interval=None):
            self.hass = hass
            self.logger = logger
            self.name = name
            self.update_interval = update_interval
            self.data = None

        def __class_getitem__(cls, _item):
            return cls

    sys.modules[
        "homeassistant.helpers.update_coordinator"
    ].DataUpdateCoordinator = _MockDUC
    sys.modules["homeassistant.helpers.update_coordinator"].UpdateFailed = type(
        "UpdateFailed", (Exception,), {}
    )
    sys.modules["homeassistant.exceptions"].ConfigEntryAuthFailed = type(
        "ConfigEntryAuthFailed", (Exception,), {}
    )
else:
    import threading

    import pytest
    from homeassistant.helpers import frame

    @pytest.fixture(autouse=True)
    def _ensure_ha_frame_helper():
        """Ensure HA frame helper is initialized even when tests pass a mock hass."""
        _mock_hass = MagicMock()
        _mock_hass.loop = MagicMock(spec=["call_soon_threadsafe"])
        _mock_hass.loop_thread_id = threading.get_ident()
        frame.async_setup(_mock_hass)
        yield
