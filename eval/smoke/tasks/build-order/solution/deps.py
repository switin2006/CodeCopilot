import heapq


class CycleError(Exception):
    """Raised when dependencies form a cycle."""


def build_order(deps):
    """Order packages so that each comes after everything it depends on."""
    requires = {}
    for package, needed in deps.items():
        requires.setdefault(package, set()).update(needed)
        for dep in needed:
            requires.setdefault(dep, set())
    dependents = {package: set() for package in requires}
    for package, needed in requires.items():
        for dep in needed:
            dependents[dep].add(package)
    remaining = {package: len(needed) for package, needed in requires.items()}
    ready = [package for package, count in remaining.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        package = heapq.heappop(ready)
        order.append(package)
        for user in dependents[package]:
            remaining[user] -= 1
            if remaining[user] == 0:
                heapq.heappush(ready, user)
    if len(order) != len(requires):
        raise CycleError("dependencies contain a cycle")
    return order
