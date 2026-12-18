from textual.widgets import Button
from textual.containers import VerticalScroll
from textual.app import ComposeResult


class BasicMenu(VerticalScroll):
    def compose(self) -> ComposeResult:
        yield Button("Deploy (D)", id="deploy")
        yield Button("New Node (N)", id="new_node")
        yield Button("New Folder (F)", id="new_folder")
        yield Button("Advanced (V)", id="advanced")
        yield Button("MQTT (M)", id="mqtt_menu")
        yield Button("Help (?)", id="help")
        yield Button("Exit (X)", id="exit")
