import os

DEFAULTS = {"port": 8080, "debug": False, "name": "app", "timeout": 2.5}


class ConfigError(Exception):
    """Raised when an environment override can't be used."""


def load_config(env=None):
    """Return the settings, with APP_<KEY> environment variables applied."""
    env = os.environ if env is None else env
    config = DEFAULTS
    for key, default in DEFAULTS.items():
        raw = env.get("APP_" + key.upper())
        if raw is not None:
            config[key] = type(default)(raw)
    return config
