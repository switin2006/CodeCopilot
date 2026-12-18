def flatten(data, parent_key="", sep="."):
    """Flatten nested dicts: {"a": {"b": 1}} -> {"a.b": 1}."""
    result = {}
    for key, value in data.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else str(key)
        if isinstance(value, dict) and value:
            result.update(flatten(value, new_key, sep))
        else:
            result[new_key] = value
    return result
