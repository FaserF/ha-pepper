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
