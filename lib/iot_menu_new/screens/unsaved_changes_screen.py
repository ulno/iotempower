from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label


class UnsavedChangesScreen(ModalScreen[str | None]):
    """Ask whether to save dirty edits before leaving the editor."""

    BINDINGS = [
        Binding("escape", "stay", "Keep editing"),
    ]

    def __init__(self, file_path: Path, **kwargs):
        super().__init__(**kwargs)
        self.file_path = Path(file_path)

    def compose(self) -> ComposeResult:
        with Vertical(id="unsaved_dialog"):
            yield Label(f"Unsaved changes in {self.file_path}")
            yield Label("Save changes before closing?")
            yield Button("Save", id="unsaved_save", variant="primary", compact=True)
            yield Button("Discard", id="unsaved_discard", variant="error", compact=True)
            yield Button("Keep editing", id="unsaved_stay", compact=True)

    @on(Button.Pressed, "#unsaved_save")
    def save_button(self) -> None:
        self.dismiss("save")

    @on(Button.Pressed, "#unsaved_discard")
    def discard_button(self) -> None:
        self.dismiss("discard")

    @on(Button.Pressed, "#unsaved_stay")
    def stay_button(self) -> None:
        self.dismiss(None)

    def action_stay(self) -> None:
        self.dismiss(None)
