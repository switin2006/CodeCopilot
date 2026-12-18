import os

DEFAULTS = {"port": 8080, "debug": False, "name": "app", "timeout": 2.5}

_TRUE = {"true", "yes", "on", "1"}
_FALSE = {"false", "no", "off", "0"}


class ConfigError(Exception):
    """Raised when an environment override can't be used."""


def _convert(raw, default):
    text = raw.strip()
    if isinstance(default, bool):
        lowered = text.lower()
        if lowered in _TRUE:
            return True
        if lowered in _FALSE:
            return False
        raise ValueError(f"not a boolean: {raw!r}")
    return type(default)(text)


def load_config(env=None):
    """Return the settings, with APP_<KEY> environment variables applied."""
    env = os.environ if env is None else env
    config = dict(DEFAULTS)
    for key, default in DEFAULTS.items():
        name = "APP_" + key.upper()
        raw = env.get(name)
        if raw is None:
            continue
        try:
            config[key] = _convert(raw, default)
        except ValueError as exc:
            raise ConfigError(f"{name}: {exc}") from None
    return config
