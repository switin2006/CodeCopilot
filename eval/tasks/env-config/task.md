# Fix environment overrides in `load_config`

`load_config(env)` in `config.py` starts from `DEFAULTS` and lets environment variables named `APP_<KEY>` override each setting, converting the text to the default's type. For example `APP_PORT=9000` sets `port` to the integer `9000`.

Bugs reported:

1. `APP_DEBUG=false` turns debug **on**. Booleans should accept `true`/`false`, `yes`/`no`, `on`/`off` and `1`/`0`, in any case and with surrounding spaces. Anything else is invalid.
2. After one call with overrides, later calls without them still return the overridden values. `DEFAULTS` must never change.
3. A bad value such as `APP_PORT=abc` crashes with a bare `ValueError`. It should raise the existing `ConfigError`, with the variable name (e.g. `APP_PORT`) in the message.
4. Surrounding spaces should be stripped from all values, e.g. `APP_NAME="  web  "` gives `"web"`.

Variables that don't match a known key are ignored. `env` defaults to `os.environ` when not given. Keep the existing names and signatures.
