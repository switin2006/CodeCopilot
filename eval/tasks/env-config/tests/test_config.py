import pytest

import config
from config import ConfigError, load_config

ORIGINAL = {"port": 8080, "debug": False, "name": "app", "timeout": 2.5}


def test_defaults():
    assert load_config({}) == ORIGINAL


def test_overrides_convert_types():
    cfg = load_config({"APP_PORT": "9000", "APP_TIMEOUT": "0.5", "APP_NAME": "web"})
    assert cfg == {"port": 9000, "debug": False, "name": "web", "timeout": 0.5}
    assert type(cfg["port"]) is int


@pytest.mark.parametrize("raw, expected", [
    ("true", True), ("True", True), ("YES", True), ("on", True), ("1", True), ("  yes ", True),
    ("false", False), ("False", False), ("no", False), ("OFF", False), ("0", False), (" false\n", False),
])
def test_booleans(raw, expected):
    assert load_config({"APP_DEBUG": raw})["debug"] is expected


@pytest.mark.parametrize("env, name", [
    ({"APP_DEBUG": "maybe"}, "APP_DEBUG"),
    ({"APP_DEBUG": ""}, "APP_DEBUG"),
    ({"APP_PORT": "abc"}, "APP_PORT"),
    ({"APP_TIMEOUT": "soon"}, "APP_TIMEOUT"),
])
def test_bad_values_raise_config_error(env, name):
    with pytest.raises(ConfigError) as info:
        load_config(env)
    assert name in str(info.value)


def test_defaults_never_change():
    load_config({"APP_PORT": "1", "APP_DEBUG": "yes"})
    assert config.DEFAULTS == ORIGINAL
    assert load_config({}) == ORIGINAL


def test_result_is_a_copy():
    cfg = load_config({})
    cfg["port"] = 1
    assert load_config({})["port"] == 8080


def test_whitespace_stripped():
    cfg = load_config({"APP_NAME": "  web  ", "APP_PORT": " 9000 "})
    assert cfg["name"] == "web"
    assert cfg["port"] == 9000


def test_unknown_variables_ignored():
    assert load_config({"APP_COLOR": "red", "PORT": "1"}) == ORIGINAL


def test_uses_os_environ_by_default(monkeypatch):
    monkeypatch.setenv("APP_PORT", "7000")
    assert load_config()["port"] == 7000
