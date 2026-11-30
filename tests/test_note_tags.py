import pickle

import pytest

from assistant.cli import bot
from assistant.notes.note import Note
from assistant.notes.notebook import NoteBook
from assistant.storage import storage


def test_note_tags_are_independent_and_normalized():
    note = Note("Meeting", [" Work ", "WORK", "important"])
    other = Note("Shopping")

    assert note.tags == ["work", "important"]
    assert other.tags == []
    note.remove_tag(" WORK ")
    assert note.tags == ["important"]
    assert "tags: important" in str(note)
    note.text = "Updated meeting"
    assert note.tags == ["important"]


@pytest.mark.parametrize("method", ["add_tag", "remove_tag"])
@pytest.mark.parametrize("tag", ["", "   "])
def test_empty_tags_are_rejected(method, tag):
    note = Note("Meeting")
    with pytest.raises(ValueError, match="Tag cannot be empty"):
        getattr(note, method)(tag)
    assert note.tags == []


def test_removing_missing_tag_keeps_existing_tags():
    note = Note("Meeting", ["work"])
    with pytest.raises(ValueError, match="Tag missing not found"):
        note.remove_tag("missing")
    assert note.tags == ["work"]


def test_legacy_saved_notes_support_tags(tmp_path):
    notebook = NoteBook()
    note = Note("Legacy note")
    del note.tags
    note_id = notebook.add(note)
    path = tmp_path / "legacy.pkl"
    path.write_bytes(pickle.dumps(notebook))

    loaded = storage.load_data(path, NoteBook)

    assert loaded[note_id].tags == []
    loaded[note_id].add_tag("work")
    assert loaded[note_id].tags == ["work"]


@pytest.mark.parametrize("handler,args,message", [
    (bot.add_tag, [], "Give me a note ID and a tag please."),
    (bot.remove_tag, ["1"], "Give me a note ID and a tag please."),
    (bot.show_tags, [], "Give me a note ID please."),
    (bot.add_tag, ["abc", "work"], "Note ID must be a number."),
    (bot.remove_tag, ["99", "work"], "Note 99 not found."),
    (bot.show_tags, ["99"], "Note 99 not found."),
    (bot.remove_tag, ["1", "work"], "Tag work not found."),
    (bot.add_tag, ["1", "   "], "Tag cannot be empty."),
    (bot.show_tags, ["1"], "No tags."),
])
def test_tag_command_errors(handler, args, message):
    notebook = NoteBook()
    notebook.add(Note("Meeting"))

    assert handler(args, notebook) == message
    assert notebook[1].tags == []


def test_cli_tags_survive_restarts_and_removal(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(bot, "NOTEBOOK_FILE", tmp_path / "notebook.pkl")
    monkeypatch.setattr(bot, "CONTACTS_FILE", tmp_path / "contacts.pkl")

    def run(commands):
        inputs = iter(commands)
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        bot.main()
        return capsys.readouterr().out

    output = run([
        'add-note "Project meeting"', 'add-tag 1 Work',
        'add-tag 1 WORK', 'add-tag 1 "next week"', 'exit',
    ])
    assert "Tag added." in output
    loaded = storage.load_data(bot.NOTEBOOK_FILE, NoteBook)
    assert loaded[1].tags == ["work", "next week"]

    output = run([
        'show-tags 1', 'search-note meeting',
        'remove-tag 1 WORK', 'exit',
    ])
    assert "work, next week" in output
    assert "| ID" in output
    assert "Project meeting" in output
    assert "work, next week" in output
    loaded = storage.load_data(bot.NOTEBOOK_FILE, NoteBook)
    assert loaded[1].tags == ["next week"]
    output = run(['show-tags 1', 'exit'])
    assert "next week" in output
    assert "work" not in output


def test_find_by_tag_ignores_case_and_spaces():
    notebook = NoteBook()
    first = notebook.add(Note("Meeting", ["work"]))
    notebook.add(Note("Shopping", ["home"]))

    assert list(notebook.find_by_tag(" WORK ")) == [first]
    assert notebook.find_by_tag("missing") == {}
    assert notebook.find_by_tag("  ") == {}


def test_search_tag_command():
    notebook = NoteBook()
    notebook.add(Note("Meeting", ["work"]))

    assert "Meeting" in bot.search_tag(["work"], notebook)
    assert bot.search_tag(["home"], notebook) == "No notes found."
    assert "tag" in bot.search_tag([], notebook)
