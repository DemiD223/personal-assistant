import pytest

from assistant.cli import bot


@pytest.mark.parametrize("command", [
    "hello", "help", "exit", "close", "contacts", "notes", "add",
    "change", "phone", "rename", "remove-phone", "delete-contact", "all",
    "search-contact", "add-email", "add-address", "add-birthday",
    "show-birthday", "birthdays", "add-note", "edit-note", "search-note",
    "delete-note", "add-tag", "remove-tag", "show-tags", "all-notes",
])
def test_suggestions_cover_every_command(command):
    assert bot.suggest_command(command + "x") == (
        f"Можливо, ви мали на увазі: {command}"
    )


@pytest.mark.parametrize("typo,expected", [
    ("hlep", "help"), ("PHNOE", "phone"),
    ("serch-contact", "search-contact"),
    ("add-tga", "add-tag"), ("exi", "exit"),
])
def test_common_typos(typo, expected):
    assert bot.suggest_command(typo) == (
        f"Можливо, ви мали на увазі: {expected}"
    )


@pytest.mark.parametrize("command", ["", "zzzzzzzzzz", "1234567890"])
def test_unrelated_input_has_no_suggestion(command):
    assert bot.suggest_command(command) == "Invalid command."


def test_cli_suggests_without_executing_and_continues(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(bot, "CONTACTS_FILE", tmp_path / "contacts.pkl")
    monkeypatch.setattr(bot, "NOTEBOOK_FILE", tmp_path / "notes.pkl")
    inputs = iter([
        'add-not "Do not save this"', 'HLEP', 'zzzzzzzzzz',
        'hello', 'exit',
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def unexpected_save(*args):
        pytest.fail("A mistyped command must not save data")

    monkeypatch.setattr(bot, "save_data", unexpected_save)
    bot.main()
    output = capsys.readouterr().out

    assert "Можливо, ви мали на увазі: add-note" in output
    assert "Можливо, ви мали на увазі: help" in output
    assert "Invalid command." in output
    assert "How can I help you?" in output
    assert "Good bye!" in output
    assert "Note 1 added." not in output
