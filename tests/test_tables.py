from datetime import datetime
import unicodedata

from assistant.cli import bot
from assistant.cli.tables import contacts_table, notes_table, render_table
from assistant.contacts.address_book import AddressBook
from assistant.contacts.record import Record
from assistant.notes.note import Note
from assistant.notes.notebook import NoteBook


def test_table_layout_and_truncation():
    output = render_table(["Text"], [["123456789"], [None]], [8])

    assert output == (
        "+----------+\n"
        "| Text     |\n"
        "+----------+\n"
        "| 12345... |\n"
        "| -        |\n"
        "+----------+"
    )


def test_table_normalizes_multiline_and_aligns_unicode():
    output = render_table(
        ["Text"], [["Перша\nдруга\tтретя"], ["漢字" * 20],
                   ["Cafe\u0301"], ["hello\x1b[31m"]], [12]
    )
    assert len(output.splitlines()) == 8
    assert "\t" not in output
    assert "\x1b" not in output
    widths = {
        sum(
            0 if unicodedata.combining(char) else
            2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
            for char in line
        )
        for line in output.splitlines()
    }
    assert len(widths) == 1
    assert "..." in output


def test_contacts_show_all_fields_and_preserve_full_data():
    book = AddressBook()
    record = Record("Ivan " + "Petrenko" * 10)
    record.add_phone("0671234567")
    record.add_phone("0991234567")
    record.add_email("verylongemailaddress@example.com")
    record.add_address("Kyiv " + "Main Street " * 10 + "unique-place")
    record.add_birthday("15.05.1990")
    book.add_record(record)
    book.add_record(Record("Anna"))
    original = str(record)

    output = bot.show_all(book)

    for value in ["Name", "Phones", "Email", "Address", "Birthday",
                  "0671234567", "0991234567", "15.05.1990", "Anna", "..."]:
        assert value in output
    assert len({len(line) for line in output.splitlines()}) == 1
    assert len(output.splitlines()) == 6
    assert "None" not in output
    results = bot.search_contact(["unique-place"], book)
    assert results == contacts_table([record])
    assert str(record) == original


def test_notes_show_id_tags_date_and_preserve_long_text():
    notebook = NoteBook()
    text = "Project meeting\n" + "details " * 30 + "unique-query"
    note = Note(text, ["work", "important" * 10])
    note.created_at = datetime(2026, 11, 28, 12, 30)
    notebook.add(note)
    notebook.add(Note("Shopping"))

    output = bot.show_all_notes(notebook)

    for value in ["ID", "Text", "Tags", "Created", "Project meeting",
                  "work", "28.11.2026 12:30", "Shopping", "..."]:
        assert value in output
    assert len(output.splitlines()) == 6
    assert len({len(line) for line in output.splitlines()}) == 1
    assert note.text == text
    results = bot.search_note(["unique-query"], notebook)
    assert results == notes_table({1: note})


def test_empty_lists_keep_friendly_messages():
    assert bot.show_all(AddressBook()) == "No contacts saved."
    assert bot.show_all_notes(NoteBook()) == "No notes saved."
    assert bot.search_note(["missing"], NoteBook()) == "No notes found."


def test_cli_lists_and_searches_tables_without_saving(monkeypatch, capsys):
    book = AddressBook()
    book.add_record(Record("Ivan"))
    notebook = NoteBook()
    notebook.add(Note("Meeting", ["work"]))
    monkeypatch.setattr(
        bot, "load_data",
        lambda path, factory: book if factory is AddressBook else notebook,
    )
    inputs = iter([
        "all", "search-contact Ivan", "all-notes",
        "search-note Meeting", "notes", "exit",
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    saves = []
    monkeypatch.setattr(bot, "save_data", lambda *args: saves.append(args))

    bot.main()
    output = capsys.readouterr().out

    assert output.count("| Name") == 2
    assert output.count("| ID") == 2
    assert "Ivan" in output
    assert "Meeting" in output
    assert "work" in output
    assert "all-notes" in output
    assert "Invalid command" not in output
    assert saves == []
