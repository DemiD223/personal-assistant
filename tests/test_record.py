
from datetime import date, timedelta

import pytest

from assistant.contacts.record import Record


def test_add_phone():
    record = Record("Test User")

    record.add_phone("0671234567")

    assert len(record.phones) == 1
    assert record.phones[0].value == "0671234567"


def test_add_duplicate_phone():
    record = Record("Test User")
    record.add_phone("0671234567")

    with pytest.raises(ValueError, match="already exists"):
        record.add_phone("0671234567")

    assert len(record.phones) == 1


def test_edit_phone():
    record = Record("Test User")
    record.add_phone("0671234567")

    record.edit_phone("0671234567", "0677654321")

    assert record.phones[0].value == "0677654321"


def test_edit_phone_to_existing_number():
    record = Record("Test User")
    record.add_phone("0671234567")
    record.add_phone("0677654321")

    with pytest.raises(ValueError, match="already exists"):
        record.edit_phone("0677654321", "0671234567")

    assert len(record.phones) == 2


def test_edit_nonexistent_phone():
    record = Record("Test User")

    with pytest.raises(ValueError, match="Phone not found"):
        record.edit_phone("0000000000", "0671234567")


# Email tests

def test_add_valid_email():
    record = Record("Test User")

    record.add_email("test@example.com")

    assert record.email.value == "test@example.com"


@pytest.mark.parametrize(
    "email",
    [
        "invalid-email",
        "test@",
        "@example.com",
        "test@example",
        "test@@example.com",
    ],
)
def test_add_invalid_email(email):
    record = Record("Test User")

    with pytest.raises(ValueError, match="Invalid email format"):
        record.add_email(email)


# Address tests

def test_add_valid_address():
    record = Record("Test User")

    record.add_address("Kyiv, Khreshchatyk Street, 1")

    assert record.address.value == "Kyiv, Khreshchatyk Street, 1"


def test_add_address_strips_whitespace():
    record = Record("Test User")

    record.add_address("  Kyiv, Ukraine  ")

    assert record.address.value == "Kyiv, Ukraine"


def test_add_empty_address():
    record = Record("Test User")

    with pytest.raises(ValueError, match="Address cannot be empty"):
        record.add_address("   ")


# Birthday tests

def test_add_valid_birthday():
    record = Record("Test User")

    record.add_birthday("31.01.1984")

    assert str(record.birthday) == "31.01.1984"


@pytest.mark.parametrize(
    "birthday",
    [
        "1984-01-31",
        "31/01/1984",
        "31.02.1984",
        "invalid-date",
    ],
)
def test_add_invalid_birthday(birthday):
    record = Record("Test User")

    with pytest.raises(ValueError, match="Invalid date format"):
        record.add_birthday(birthday)


def test_add_future_birthday():
    record = Record("Test User")
    future_date = (date.today() + timedelta(days=1)).strftime(
        "%d.%m.%Y"
    )

    with pytest.raises(
        ValueError,
        match="Birthday cannot be in the future",
    ):
        record.add_birthday(future_date)
