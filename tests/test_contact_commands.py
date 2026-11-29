import pytest

from assistant.cli.bot import (
    add_address,
    add_birthday,
    add_email,
    change_contact,
    delete_contact,
    remove_phone,
    rename_contact,
    show_birthday,
)
from assistant.contacts.address_book import AddressBook
from assistant.contacts.record import Record


@pytest.fixture
def book():
    """Create an address book with one test contact."""
    address_book = AddressBook()
    record = Record("Ivan Petrenko")
    record.add_phone("0671234567")
    address_book.add_record(record)
    return address_book


# Email command tests

def test_add_email_command(book):
    result = add_email(
        ["Ivan Petrenko", "ivan@example.com"],
        book,
    )

    assert result == "Email added."
    assert book.find("Ivan Petrenko").email.value == "ivan@example.com"


def test_add_invalid_email_command(book):
    result = add_email(
        ["Ivan Petrenko", "invalid-email"],
        book,
    )

    assert result == "Invalid email format."


# Address command tests

def test_add_address_command(book):
    result = add_address(
        ["Ivan Petrenko", "Kyiv,", "Ukraine"],
        book,
    )

    assert result == "Address added."
    assert book.find("Ivan Petrenko").address.value == "Kyiv, Ukraine"


def test_add_empty_address_command(book):
    result = add_address(["Ivan Petrenko", "   "], book)

    assert result == "Address cannot be empty."


# Birthday command tests

def test_add_birthday_command(book):
    result = add_birthday(
        ["Ivan Petrenko", "31.01.1984"],
        book,
    )

    assert result == "Birthday added."
    assert str(book.find("Ivan Petrenko").birthday) == "31.01.1984"


def test_show_birthday_command(book):
    add_birthday(["Ivan Petrenko", "31.01.1984"], book)

    result = show_birthday(["Ivan Petrenko"], book)

    assert result == "Ivan Petrenko: 31.01.1984"


def test_show_birthday_without_birthday(book):
    result = show_birthday(["Ivan Petrenko"], book)

    assert result == "Ivan Petrenko has no birthday set."


# Edit contact tests

def test_change_contact_command(book):
    result = change_contact(
        ["Ivan Petrenko", "0671234567", "0677654321"],
        book,
    )

    assert result == "Contact updated."
    assert book.find("Ivan Petrenko").phones[0].value == "0677654321"


def test_rename_contact_command(book):
    result = rename_contact(
        ["Ivan Petrenko", "Ivan Smith"],
        book,
    )

    assert result == "Contact renamed."
    assert book.find("Ivan Petrenko") is None
    assert book.find("Ivan Smith") is not None


def test_rename_contact_to_existing_name(book):
    book.add_record(Record("John Doe"))

    result = rename_contact(
        ["Ivan Petrenko", "John Doe"],
        book,
    )

    assert result == "Contact John Doe already exists."
    assert book.find("Ivan Petrenko") is not None


# Delete contact tests

def test_delete_contact_command(book):
    result = delete_contact(["Ivan Petrenko"], book)

    assert result == "Contact Ivan Petrenko deleted."
    assert book.find("Ivan Petrenko") is None


def test_delete_nonexistent_contact(book):
    result = delete_contact(["Unknown"], book)

    assert result == "Contact Unknown not found."


def test_remove_phone_command(book):
    result = remove_phone(
        ["Ivan Petrenko", "0671234567"],
        book,
    )

    assert result == "Phone removed."
    assert book.find("Ivan Petrenko").phones == []


def test_remove_nonexistent_phone(book):
    result = remove_phone(
        ["Ivan Petrenko", "0000000000"],
        book,
    )

    assert result == "Phone not found."


def test_change_contact_not_found(book):
    result = change_contact(
        ["Unknown", "0671234567", "0677654321"],
        book,
    )

    assert result == "Contact Unknown not found."
