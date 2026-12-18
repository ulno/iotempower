from __future__ import annotations

import os
import shlex
from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static, TextArea

from editor_helpers import available_boards, command_examples, set_board
from screens.editor_picker_screen import EditorPickerScreen
from screens.help_screen import HelpScreen
from screens.unsaved_changes_screen import UnsavedChangesScreen
from screens.wifi_setup.wifi_setup_system_conf_screen import WifiSetupSystemconf


class FileEditorScreen(Screen):
    BINDINGS = [
        Binding("escape", "cancel_editor", "Cancel"),
        Binding("ctrl+s", "save_file", "Save"),
        Binding("alt+e", "edit_external", "External editor"),
        Binding("question_mark", "show_help", "Help"),
    ]

    def __init__(self, file_path: Path, **kwargs):
        super().__init__(**kwargs)
        self.file_path = Path(file_path)
        self.editor = TextArea(id="file_editor")
        self.status = Static("", id="editor_status")
        self.helper_kind = self._helper_kind()
        self.helper_button: Button | None = None
        self._saved_text = ""

    def _helper_kind(self) -> str | None:
        if self.file_path.name == "setup.cpp":
            return "commands"
        if self.file_path.name == "node.conf":
            return "boards"
        if self.file_path.name == "system.conf":
            return "system"
        return None

    def _helper_label(self) -> str:
        if self.helper_kind == "commands":
            return "Example"
        if self.helper_kind == "boards":
            return "Board"
        if self.helper_kind == "system":
            return "Generator"
        return ""

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(f"Editing: {self.file_path}", id="editor_path")
        with Vertical():
            yield self.editor
            yield self.status
            with Horizontal(id="editor_actions"):
                if self.helper_kind is not None:
                    self.helper_button = Button(
                        self._helper_label(),
                        id="editor_helper",
                        compact=True,
                    )
                    yield self.helper_button
                yield Button("Save", id="save_file", compact=True)
                yield Button("Revert", id="revert_file", compact=True)
                yield Button("External (Alt+E)", id="editor_external", compact=True)
                yield Button("Cancel", id="close_editor", compact=True)
                yield Button(
                    "Help (?)",
                    id="editor_help",
                    compact=True,
                )
        yield Footer()

    @property
    def is_dirty(self) -> bool:
        return self.editor.text != self._saved_text

    def _load_from_disk(self) -> bool:
        try:
            content = self.file_path.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            self.status.update(f"[red]Could not open file: {error}[/red]")
            return False
        self._saved_text = content
        self.editor.load_text(content)
        self.editor.focus()
        return True

    def on_mount(self) -> None:
        self._load_from_disk()

    def _save(self) -> bool:
        try:
            self.file_path.write_text(
                self.editor.text,
                encoding="utf-8",
                newline="",
            )
            self._saved_text = self.editor.text
            self.status.update("[green]Saved[/green]")
            return True
        except OSError as error:
            self.status.update(f"[red]Could not save file: {error}[/red]")
            return False

    def _with_clean_buffer(self, next_action) -> None:
        """Run next_action after handling any dirty changes."""
        if not self.is_dirty:
            next_action()
            return

        def handle(choice: str | None) -> None:
            if choice == "save":
                if not self._save():
                    return
            elif choice != "discard":
                self.editor.focus()
                return
            next_action()

        self.app.push_screen(
            UnsavedChangesScreen(self.file_path),
            callback=handle,
        )

    def request_close(self, next_action=None) -> None:
        """Close the editor, asking to save or discard dirty changes."""
        def finish() -> None:
            if next_action is None:
                self.app.pop_screen()
            else:
                next_action()

        self._with_clean_buffer(finish)

    @on(Button.Pressed, "#save_file")
    def save_file(self) -> None:
        self._save()

    def action_save_file(self) -> None:
        self._save()

    @on(Button.Pressed, "#revert_file")
    def revert_file(self) -> None:
        if self._load_from_disk():
            self.status.update("[yellow]Reverted to saved file.[/yellow]")

    @on(Button.Pressed, "#close_editor")
    def close_button(self) -> None:
        self.request_close()

    def action_cancel_editor(self) -> None:
        self.request_close()

    @on(Button.Pressed, "#editor_external")
    def external_button(self) -> None:
        self.action_edit_external()

    def action_edit_external(self) -> None:
        def edit() -> None:
            try:
                with self.app.suspend():
                    result = os.system(shlex.join(["iot_edit", str(self.file_path)]))
            except Exception as error:  # e.g. browser or test terminal
                self.status.update(
                    f"[red]External editor not available: {error}[/red]"
                )
                return
            if self._load_from_disk():
                if result != 0:
                    self.status.update(
                        f"[yellow]External editor exited with code {result}; "
                        "reloaded file.[/yellow]"
                    )
                else:
                    self.status.update(
                        "[green]Reloaded after external edit.[/green]"
                    )

        self._with_clean_buffer(edit)

    @on(Button.Pressed, "#editor_help")
    def help_button(self) -> None:
        self.action_show_help()

    def action_show_help(self) -> None:
        self.app.push_screen(HelpScreen("editor"))

    @on(Button.Pressed, "#editor_helper")
    def helper_button_pressed(self) -> None:
        self.action_editor_helper()

    def action_editor_helper(self) -> None:
        if self.helper_kind == "system":
            self._open_system_generator()
        elif self.helper_kind == "commands":
            examples = command_examples()
            if not examples:
                self.status.update("[red]No command examples found.[/red]")
                return
            options = [
                (
                    f"{name}: {snippet.splitlines()[0][:80]}",
                    snippet,
                )
                for name, snippet in examples
            ]
            self.app.push_screen(
                EditorPickerScreen("Insert command example", options),
                callback=self._insert_example,
            )
        elif self.helper_kind == "boards":
            boards = available_boards()
            if not boards:
                self.status.update("[red]No boards found.[/red]")
                return
            options = [(board, board) for board in boards]
            self.app.push_screen(
                EditorPickerScreen("Choose board", options),
                callback=self._choose_board,
            )

    def _insert_example(self, snippet: str | None) -> None:
        if not snippet or not snippet.strip():
            return
        text = snippet.rstrip("\n") + "\n"
        selection = self.editor.selection
        if selection.start != selection.end:
            self.editor.replace(text, selection.start, selection.end)
        else:
            self.editor.insert(text)
        self.status.update("[green]Inserted command example.[/green]")

    def _choose_board(self, board: str | None) -> None:
        if not board:
            return
        self.editor.load_text(set_board(self.editor.text, board))
        self.status.update(f"[green]Board set to {board}.[/green]")

    def _open_system_generator(self) -> None:
        system_path = self.file_path.parent

        def leave() -> None:
            self.app.pop_screen()
            self.app.push_screen(WifiSetupSystemconf(False, system_path))

        self.request_close(next_action=leave)
