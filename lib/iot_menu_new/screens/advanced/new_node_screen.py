from __future__ import annotations

from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

from messages.refresh_screen import Refresh
from script_activation_logic.basic.new_node_script import deploy_script


class NewNode(Screen):
    """Create a node folder with a user-provided name."""

    def __init__(self, start_path: str | Path | None = None, **kwargs):
        super().__init__(**kwargs)
        self.current_path = Path(start_path or Path.cwd())

    def compose(self) -> ComposeResult:
        yield Label(f"Create a new node in {self.current_path}")
        yield Input(placeholder="Node folder name", id="name", value="new-node")
        yield Button("Create Node", id="create_node")
        yield Static("", id="create_status")
        yield Button("Go back", id="pop")

    @on(Button.Pressed, "#create_node")
    def create_node(self) -> None:
        status = self.query_one("#create_status", Static)
        name = self.query_one("#name", Input).value.strip()
        if not name or name in (".", "..") or "/" in name or "\\" in name:
            status.update("[red]Enter a single folder name.[/red]")
            return
        stdout, stderr, code = deploy_script(self.current_path, name)
        if code != 0:
            message = stderr.strip() or stdout.strip() or f"exit {code}"
            status.update(f"[red]Could not create node: {message}[/red]")
            return
        status.update(f"[green]Created node {name}.[/green]")
        self.post_message(Refresh())
