import pytest

from assistant.cli.bot import parse_input, search_contact
from assistant.contacts.address_book import AddressBook
from assistant.contacts.record import Record


def test_parse_simple_command():
    command, args = parse_input("hello")

    assert command == "hello"
    assert args == []


def test_parse_command_with_quoted_name():
    command, args = parse_input(
        'add "Ivan Petrenko" 0671234567'
    )

    assert command == "add"
    assert args == ["Ivan Petrenko", "0671234567"]


def test_parse_note_with_quotes():
    command, args = parse_input(
        'add-note "Python project meeting"'
    )

    assert command == "add-note"
    assert args == ["Python project meeting"]


def test_parse_empty_input():
    command, args = parse_input("")

    assert command == ""
    assert args == []


def test_parse_command_case_insensitive():
    command, args = parse_input("HELLO")

    assert command == "hello"
    assert args == []


def test_parse_unclosed_quotes():
    with pytest.raises(ValueError):
        parse_input('add "Ivan Petrenko 0671234567')


@pytest.mark.parametrize("query", [
    "EXAMPLE.COM", "Kyiv Main Street", "15.05.1990",
])
def test_search_contact_by_extended_fields(query):
    book = AddressBook()
    record = Record("Ivan")
    record.add_email("ivan@example.com")
    record.add_address("Kyiv Main Street 10")
    record.add_birthday("15.05.1990")
    book.add_record(record)
    command, args = parse_input(f"search-contact {query}")

    assert command == "search-contact"
    output = search_contact(args, book)
    assert "| Name" in output
    assert "Ivan" in output
    assert "ivan@example.com" in output
    assert "Kyiv Main Street 10" in output
    assert "15.05.1990" in output


def test_search_contact_no_matches():
    book = AddressBook()
    book.add_record(Record("Ivan"))

    assert search_contact(["unknown"], book) == "No contacts found."
