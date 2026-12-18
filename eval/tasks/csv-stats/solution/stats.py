import csv
import io


def column_stats(csv_text):
    """Count, min, max and mean for each numeric column of a CSV string."""
    rows = list(csv.reader(io.StringIO(csv_text)))
    if not rows:
        return {}
    header, data = rows[0], rows[1:]
    stats = {}
    for index, name in enumerate(header):
        values = []
        numeric = True
        for row in data:
            raw = row[index].strip() if index < len(row) else ""
            if not raw:
                continue
            try:
                values.append(float(raw))
            except ValueError:
                numeric = False
                break
        if numeric and values:
            stats[name] = {
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / len(values),
            }
    return stats
