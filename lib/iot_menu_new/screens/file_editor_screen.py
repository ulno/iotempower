from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static, TextArea

from editor_helpers import available_boards, command_examples, set_board
from screens.editor_picker_screen import EditorPickerScreen
from screens.wifi_setup.wifi_setup_system_conf_screen import WifiSetupSystemconf


class FileEditorScreen(Screen):
    BINDINGS = [
        Binding("escape", "close_editor", "Close"),
        Binding("f2", "editor_helper", "Helper"),
    ]

    def __init__(self, file_path: Path, **kwargs):
        super().__init__(**kwargs)
        self.file_path = Path(file_path)
        self.editor = TextArea(id="file_editor")
        self.status = Static("", id="editor_status")
        self.helper_kind = self._helper_kind()
        self.helper_button: Button | None = None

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
            return "Insert command example (F2)"
        if self.helper_kind == "boards":
            return "Choose board (F2)"
        if self.helper_kind == "system":
            return "Open system.conf generator (F2)"
        return ""

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(f"Editing: {self.file_path}", id="editor_path")
        with Vertical():
            yield self.editor
            yield self.status
            if self.helper_kind is not None:
                self.helper_button = Button(self._helper_label(), id="editor_helper")
                yield self.helper_button
            yield Button("Save", id="save_file")
            yield Button("Close", id="close_editor")
        yield Footer()

    def on_mount(self) -> None:
        try:
            content = self.file_path.read_text(encoding="utf-8", errors="replace")
            self.editor.load_text(content)
            self.editor.focus()
        except OSError as error:
            self.status.update(f"[red]Could not open file: {error}[/red]")

    @on(Button.Pressed, "#save_file")
    def save_file(self) -> None:
        try:
            self.file_path.write_text(
                self.editor.text,
                encoding="utf-8",
                newline="",
            )
            self.status.update("[green]Saved[/green]")
        except OSError as error:
            self.status.update(f"[red]Could not save file: {error}[/red]")

    @on(Button.Pressed, "#close_editor")
    def close_button(self) -> None:
        self.app.pop_screen()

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
        self.app.pop_screen()
        self.app.push_screen(WifiSetupSystemconf(False, system_path))

    def action_close_editor(self) -> None:
        self.app.pop_screen()
