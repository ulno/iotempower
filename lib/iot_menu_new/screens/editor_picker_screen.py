from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Button, Input, OptionList, Static
from textual.widgets.option_list import Option


class EditorPickerScreen(Screen[str | None]):
    """Filterable picker used by the internal editor helpers."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        title: str,
        options: list[tuple[str, str]],
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.title_text = title
        self.options_data = options
        self.filter_input = Input(placeholder="Filter...", id="editor_filter")
        self.option_list = OptionList(id="editor_options")
        self.preview = Static("", id="editor_preview")
        self._shown: list[tuple[str, str]] = []

    def compose(self) -> ComposeResult:
        yield Static(self.title_text, id="picker_title")
        yield self.filter_input
        yield self.option_list
        yield self.preview
        yield Button("Cancel", id="picker_cancel")

    def on_mount(self) -> None:
        self._populate("")
        self.filter_input.focus()

    def _populate(self, query: str) -> None:
        needle = query.strip().casefold()
        self._shown = [
            (label, value)
            for label, value in self.options_data
            if needle in label.casefold() or needle in value.casefold()
        ]
        self.option_list.clear_options()
        if self._shown:
            self.option_list.add_options(
                [
                    Option(label, id=str(index))
                    for index, (label, _value) in enumerate(self._shown)
                ]
            )
        self.preview.update("")

    @on(Input.Changed, "#editor_filter")
    def filter_changed(self, event: Input.Changed) -> None:
        self._populate(event.value)

    @on(Input.Submitted, "#editor_filter")
    def filter_submitted(self) -> None:
        if self._shown:
            self.dismiss(self._shown[0][1])

    @on(OptionList.OptionHighlighted, "#editor_options")
    def option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        if event.option.id is None:
            return
        index = int(event.option.id)
        if 0 <= index < len(self._shown):
            self.preview.update(self._shown[index][1])

    @on(OptionList.OptionSelected, "#editor_options")
    def option_selected(self, event: OptionList.OptionSelected) -> None:
        if event.option.id is None:
            return
        index = int(event.option.id)
        if 0 <= index < len(self._shown):
            self.dismiss(self._shown[index][1])

    @on(Button.Pressed, "#picker_cancel")
    def cancel_button(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)

    def on_key(self, event) -> None:
        if event.key == "down" and self.focused is self.filter_input and self._shown:
            self.option_list.focus()
            self.option_list.highlighted = 0
            event.stop()
