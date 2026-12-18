def find_conflicts(meetings):
    """Return (title, title) pairs for meetings that overlap."""
    conflicts = []
    for i in range(len(meetings) - 1):
        a, b = meetings[i], meetings[i + 1]
        if a.end >= b.start:
            conflicts.append((a.title, b.title))
    return conflicts
