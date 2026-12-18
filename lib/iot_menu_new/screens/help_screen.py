from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static

HELP_TEXT = """Menu
- Enter or click a file: built-in editor; folder: expand or open
- Backspace: parent folder
- E: external editor ($EDITOR, fresh, micro, or nano)
- ?: this help
- D deploy, N new node, F new folder, V advanced, M MQTT, X exit
- Advanced: A adopt, C WiFi, W web starter, G AP configurator,
  J classic menu, P pre-flash, I initialize serial, U upgrade,
  Y new system, E external editor, S shell, O shutdown, B/X back

Built-in editor
- Helper button: command example (setup.cpp), board picker
  (node.conf), system.conf generator (system.conf)
- Ctrl+S or Save: write changes
- External (Alt+E): open in $EDITOR, fresh, micro, or nano, then reload
- Revert: discard edits and reload the saved file
- Esc or Cancel: close; if changed, choose Save, Discard, or Keep editing
- Ctrl+Z: undo in the text area
"""


class HelpScreen(Screen):
    BINDINGS = [
        Binding("escape", "close_help", "Close"),
        Binding("question_mark", "close_help", "Close"),
    ]

    def __init__(self, context: str = "menu", **kwargs):
        super().__init__(**kwargs)
        self.context = context

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(
            "Editor help" if self.context == "editor" else "IoTempower menu help",
            id="help_title",
        )
        with VerticalScroll():
            yield Static(HELP_TEXT, id="help_text")
        yield Button("Close (Esc)", id="help_close", compact=True)
        yield Footer()

    @on(Button.Pressed, "#help_close")
    def close_button(self) -> None:
        self.app.pop_screen()

    def action_close_help(self) -> None:
        self.app.pop_screen()
