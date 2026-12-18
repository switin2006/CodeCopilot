class CycleError(Exception):
    """Raised when dependencies form a cycle."""


def build_order(deps):
    """Order packages so that each comes after everything it depends on."""
    raise NotImplementedError
