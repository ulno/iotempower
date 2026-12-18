from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

from messages.refresh_screen import Refresh


class NewFolder(Screen):
    """Create a plain folder, including nested relative paths."""

    def __init__(self, start_path: str | Path | None = None, **kwargs):
        super().__init__(**kwargs)
        self.current_path = Path(start_path or Path.cwd())

    def compose(self) -> ComposeResult:
        yield Label(f"Create a folder in {self.current_path}")
        yield Input(
            placeholder="Folder name or relative path (for example sensors/outside)",
            id="name",
        )
        yield Button("Create Folder", id="create_folder")
        yield Static("", id="create_status")
        yield Button("Go back", id="pop")

    @on(Button.Pressed, "#create_folder")
    def create_folder(self) -> None:
        status = self.query_one("#create_status", Static)
        raw = self.query_one("#name", Input).value.strip()
        if not raw:
            status.update("[red]Enter a folder name.[/red]")
            return
        relative = Path(raw)
        if relative.is_absolute() or ".." in relative.parts:
            status.update("[red]Use a relative path inside the current folder.[/red]")
            return
        target = self.current_path / relative
        try:
            target.mkdir(parents=True)
        except FileExistsError:
            status.update(f"[red]Folder already exists: {target}[/red]")
            return
        except OSError as error:
            status.update(f"[red]Could not create folder: {error}[/red]")
            return
        status.update(f"[green]Created folder {target}.[/green]")
        self.post_message(Refresh())
