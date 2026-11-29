"""AddressBook: storage of contact records (from homework 06)."""

from collections import UserDict
from assistant.contacts.fields import Name


class AddressBook(UserDict):
    """Stores records by contact name."""

    def add_record(self, record):
        """Add or replace a record."""
        self.data[record.name.value] = record

    def find(self, name):
        """Return a record by name or None."""
        return self.data.get(name)

    def delete(self, name):
        """Delete a record by name if it exists."""
        if name in self.data:
            del self.data[name]

    def rename(self, old_name, new_name):
        """Rename a contact."""
        record = self.data.pop(old_name)
        record.name = Name(new_name)
        self.data[new_name] = record

    def search(self, query: str):
        """Search by partial name, phone, email, address or birthday.

        Text searches ignore case. Birthdays use DD.MM.YYYY format.

        Examples:
            search("ivan") -> finds Ivan Petrenko
            search("petrenko") -> finds by last name
            search("067") -> finds by part of the phone number
            search("") -> returns an empty list
        """
        query = query.strip().lower()

        if not query:
            return []

        # It helps to search for phone numbers regardless of formatting
        phone_query = "".join(char for char in query if char.isdigit())

        results = []

        for record in self.data.values():
            fields = (
                record.name, record.email, record.address, record.birthday
            )
            if any(
                query in str(field).lower()
                for field in fields if field is not None
            ):
                results.append(record)
                continue

            for phone in record.phones:
                phone_number = "".join(
                    char for char in phone.value if char.isdigit()
                )

                if phone_query and phone_query in phone_number:
                    results.append(record)
                    break

        return results
