"""Compact console tables for contacts and notes."""

import unicodedata


def _char_width(char):
    if unicodedata.combining(char):
        return 0
    return 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1


def _width(text):
    return sum(_char_width(char) for char in text)


def _clean(value):
    text = "-" if value is None else str(value)
    text = "".join(char if char.isprintable() else " " for char in text)
    return " ".join(text.split()) or "-"


def _cell(text, width):
    if _width(text) > width:
        prefix = ""
        used = 0
        for char in text:
            char_width = _char_width(char)
            if used + char_width > width - 3:
                break
            prefix += char
            used += char_width
        text = prefix + "..."
    return text + " " * (width - _width(text))


def render_table(headers, rows, limits):
    """Render rows with bounded columns and single-line, truncated cells."""
    rows = [[_clean(value) for value in row] for row in rows]
    widths = [
        min(limit, max(_width(row[index]) for row in [headers, *rows]))
        for index, limit in enumerate(limits)
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def line(row):
        return "| " + " | ".join(
            _cell(value, width) for value, width in zip(row, widths)
        ) + " |"

    return "\n".join([
        border, line(headers), border, *(line(row) for row in rows), border,
    ])


def contacts_table(records):
    """Show all contact fields, using a dash for missing values."""
    return render_table(
        ["Name", "Phones", "Email", "Address", "Birthday"],
        [
            [record.name, "; ".join(str(p) for p in record.phones),
             record.email, record.address, record.birthday]
            for record in records
        ],
        [20, 22, 24, 26, 10],
    )


def notes_table(notes):
    """Show note IDs, text, tags and creation dates."""
    return render_table(
        ["ID", "Text", "Tags", "Created"],
        [
            [note_id, note.text, ", ".join(note.tags),
             note.created_at.strftime("%d.%m.%Y %H:%M")]
            for note_id, note in notes.items()
        ],
        [10, 42, 24, 16],
    )
