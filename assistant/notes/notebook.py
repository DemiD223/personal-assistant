from collections import UserDict


class NoteBook(UserDict):
    """Store notes by unique ID."""
    def __init__(self):
        super().__init__()
        self._next_id = 1

    def add(self, note):
        """Add a note and return ID"""
        note_id = self._next_id
        self.data[note_id] = note
        self._next_id += 1
        return note_id

    def find(self, query: str):
        """Find notes by partial text.

        Returns a dictionary with note IDs and notes.

        Examples:
            find("meeting") -> notes containing the word "meeting"
            find("project") -> notes containing the word "project"
            find("2024") -> notes containing the year "2024"
        """
        query = query.strip().lower()

        if not query:
            return {}

        return {
            note_id: note
            for note_id, note in self.data.items()
            if query in note.text.lower()
        }

    def find_by_tag(self, tag: str):
        """Find notes that have the given tag (case-insensitive)."""
        tag = tag.strip().lower()
        if not tag:
            return {}
        return {
            note_id: note
            for note_id, note in self.data.items()
            if tag in note.tags
        }

    def edit(self, note_id, new_text):
        """"Replace the text by ID"""
        if note_id not in self.data:
            raise KeyError(f"Note {note_id} not found")
        self.data[note_id].text = new_text

    def delete(self, note_id):
        """Delete note by ID"""
        if note_id not in self.data:
            raise KeyError(f"Note {note_id} not found")
        del self.data[note_id]
