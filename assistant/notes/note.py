from datetime import datetime


class Note:
    def __init__(self, text, tags=None):
        self.text = text
        self.created_at = datetime.now()
        self.tags = []
        for tag in tags or []:
            self.add_tag(tag)

    def __setstate__(self, state):
        """Load older saved notes that do not have tags yet."""
        self.__dict__.update(state)
        self.__dict__.setdefault("tags", [])

    @staticmethod
    def _normalize_tag(tag):
        tag = tag.strip().lower()
        if not tag:
            raise ValueError("Tag cannot be empty.")
        return tag

    def add_tag(self, tag):
        """Add a tag, ignoring case and duplicates."""
        tag = self._normalize_tag(tag)
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag):
        """Remove a tag, ignoring case."""
        tag = self._normalize_tag(tag)
        if tag not in self.tags:
            raise ValueError(f"Tag {tag} not found.")
        self.tags.remove(tag)

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        if not value or not value.strip():
            raise ValueError("Note text cannot be empty")
        self._text = value.strip()

    def __str__(self):
        date = self.created_at.strftime("%d.%m.%Y %H:%M")
        tags = f" | tags: {', '.join(self.tags)}" if self.tags else ""
        return f"{date} - {self.text}{tags}"
