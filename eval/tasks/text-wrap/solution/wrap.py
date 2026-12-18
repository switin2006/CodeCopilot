import re


def wrap(text, width):
    """Wrap text into lines of at most `width` characters."""
    if width < 1:
        raise ValueError("width must be at least 1")
    lines = []
    paragraphs = [p for p in re.split(r"\n[ \t]*\n\s*", text) if p.split()]
    for index, paragraph in enumerate(paragraphs):
        if index:
            lines.append("")
        current = ""
        for word in paragraph.split():
            if len(word) > width:
                if current:
                    lines.append(current)
                    current = ""
                while len(word) > width:
                    lines.append(word[:width])
                    word = word[width:]
            if not current:
                current = word
            elif len(current) + 1 + len(word) <= width:
                current += " " + word
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines
