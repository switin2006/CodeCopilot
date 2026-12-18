def find_conflicts(meetings):
    """Return (title, title) pairs for meetings that overlap."""
    ordered = sorted(meetings, key=lambda m: (m.start, m.end, m.title))
    conflicts = []
    for i, earlier in enumerate(ordered):
        for later in ordered[i + 1:]:
            if later.start >= earlier.end:
                break
            conflicts.append((earlier.title, later.title))
    return conflicts
