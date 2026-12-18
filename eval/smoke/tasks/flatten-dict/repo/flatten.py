def flatten(data, parent_key="", sep=".", result={}):
    """Flatten nested dicts: {"a": {"b": 1}} -> {"a.b": 1}."""
    for key, value in data.items():
        new_key = parent_key + sep + key if parent_key else key
        if isinstance(value, dict):
            flatten(value, key, sep, result)
        else:
            result[new_key] = value
    return result
