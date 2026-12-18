from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

from script_activation_logic.advanced.create_system_logic import (
    create_template,
    find_iot_systems_root,
    find_system_folder,
)


class SystemTemplate(Screen):
    """Ask for a name, create a system folder, then open system.conf setup."""

    def __init__(self, current_path: str | Path | None = None, **kwargs):
        super().__init__(**kwargs)
        self.current_path = Path(current_path or Path.cwd())
        self.system_folder = find_system_folder(self.current_path)

    def compose(self) -> ComposeResult:
        if self.system_folder is not None:
            yield Label(
                f"[red]Already inside a system folder: {self.system_folder}. "
                "Go to iot-systems to create a new system.[/red]"
            )
        else:
            yield Label(
                "Create a new IoT system inside iot-systems. "
                "You will continue with the system.conf generator."
            )
        yield Input(
            placeholder="New system folder name",
            id="name",
            value="new-system",
        )
        yield Button("Create System", id="template")
        yield Static("", id="create_status")
        yield Button("Go back", id="pop")

    def on_mount(self) -> None:
        if self.system_folder is not None:
            self.query_one("#template", Button).disabled = True

    @on(Button.Pressed, "#template")
    def new_system(self) -> None:
        status = self.query_one("#create_status", Static)
        if find_system_folder(self.current_path) is not None:
            status.update("[red]Already inside a system folder.[/red]")
            return
        name = self.query_one("#name", Input).value.strip()
        if not name or name in (".", "..") or "/" in name or "\\" in name:
            status.update("[red]Enter a single folder name.[/red]")
            return
        root = find_iot_systems_root(self.current_path)
        if root is None:
            status.update("[red]Not inside an iot-systems folder.[/red]")
            return
        stdout, stderr, code = create_template(self.current_path, name)
        if code != 0:
            message = stderr.strip() or stdout.strip() or f"exit {code}"
            status.update(f"[red]Could not create system: {message}[/red]")
            return
        target = root / name
        app = self.app
        app.pop_screen()
        app.open_system_generator(target)
