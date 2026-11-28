
import pytest

from assistant.contacts.address_book import AddressBook
from assistant.contacts.record import Record


def test_search_by_first_name():
    book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    book.add_record(record)

    results = book.search("ivan")

    assert len(results) == 1
    assert results[0].name.value == "Ivan Petrenko"


def test_search_by_last_name():
    book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    book.add_record(record)

    results = book.search("petrenko")

    assert len(results) == 1


def test_search_by_phone():
    book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    book.add_record(record)

    results = book.search("067")

    assert len(results) == 1


def test_search_empty_query():
    book = AddressBook()

    assert book.search("") == []


def test_search_no_results():
    book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    book.add_record(record)

    assert book.search("unknown") == []


@pytest.mark.parametrize("query", [
    "VAN", "PETRENKO", "067", "(067) 123", "EXAMPLE.COM",
    "ivan@", "KHRESHCHATYK", "kyiv khreshchatyk", "15.05.1990",
    "15.05", "1990", "  example.com  ",
])
def test_search_all_contact_fields(query):
    book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    record.add_email("Ivan@Example.com")
    record.add_address("Kyiv Khreshchatyk 10")
    record.add_birthday("15.05.1990")
    book.add_record(record)
    book.add_record(Record("Anna"))

    assert book.search(query) == [record]


def test_search_returns_contact_once_when_multiple_fields_match():
    book = AddressBook()
    record = Record("Ivan")
    record.add_email("ivan@example.com")
    record.add_address("Ivan Street")
    book.add_record(record)

    assert book.search("ivan") == [record]


@pytest.mark.parametrize("query", ["unknown", "None", "   "])
def test_search_with_missing_optional_fields(query):
    book = AddressBook()
    book.add_record(Record("Anna"))

    assert book.search(query) == []
