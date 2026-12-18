import asyncio
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MENU_DIR = ROOT / "lib" / "iot_menu_new"
if str(MENU_DIR) not in sys.path:
    sys.path.insert(0, str(MENU_DIR))

import editor_helpers
from script_activation_logic.advanced import create_system_logic


def test_command_examples_come_from_command_reference():
    examples = editor_helpers.command_examples(ROOT)
    by_name: dict[str, list[str]] = {}
    for name, snippet in examples:
        by_name.setdefault(name, []).append(snippet)
    assert len(examples) > 100
    assert any("input(" in snippet for snippet in by_name["input"])
    assert any("hcsr04(" in snippet for snippet in by_name["hcsr04"])

    rgb = by_name["rgb_strip"]
    assert len(rgb) >= 2
    assert all("rgb_strip_bus(" in snippet for snippet in rgb)
    assert not any("rgb_strip(strip2" in snippet for snippet in rgb)
    assert not any("obsolete" in snippet.lower() for snippet in rgb)

    assert len(by_name["display"]) == 3
    assert len(by_name["vl53l0x"]) == 4
    assert len(by_name["tof_distance"]) == 4
    assert "dht(ht01, D1);" in by_name["temperature"][0]


def test_available_boards_come_from_platformio_envs():
    boards = editor_helpers.available_boards(ROOT)
    assert "wemos_d1_mini" in boards
    assert "m5sticks3" in boards
    assert "esp32" in boards
    assert boards == sorted(boards, key=str.casefold)


def test_set_board_replaces_and_appends():
    original = '# config\nboard="Wemos D1 Mini"\ntopic="room1"\n'
    replaced = editor_helpers.set_board(original, "m5sticks3")
    assert 'board="m5sticks3"' in replaced
    assert 'board="Wemos D1 Mini"' not in replaced
    assert 'topic="room1"' in replaced

    appended = editor_helpers.set_board("# config\n", "esp32")
    assert appended.endswith('board="esp32"\n')


def test_system_folder_detection(tmp_path):
    systems = tmp_path / "iot-systems"
    demo = systems / "demo"
    node = demo / "node1"
    node.mkdir(parents=True)
    (demo / "system.conf").write_text("# config\n")

    assert create_system_logic.find_system_folder(node) == demo.resolve()
    assert create_system_logic.find_iot_systems_root(node) == systems.resolve()
    assert create_system_logic.find_system_folder(tmp_path) is None
    assert create_system_logic.find_iot_systems_root(tmp_path) is None


def test_create_system_template_uses_name_and_refuses_inside_system(tmp_path):
    systems = tmp_path / "iot-systems"
    systems.mkdir()
    env = os.environ.copy()
    env["IOTEMPOWER_ACTIVE"] = "yes"
    env["IOTEMPOWER_ROOT"] = str(ROOT)
    script = ROOT / "bin" / "create_system_template"

    result = subprocess.run(
        ["bash", str(script), "my-system"],
        cwd=systems,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    created = systems / "my-system"
    assert (created / "system.conf").is_file()

    node = created / "node1"
    node.mkdir()
    refused = subprocess.run(
        ["bash", str(script), "another-system"],
        cwd=node,
        env=env,
        capture_output=True,
        text=True,
    )
    assert refused.returncode != 0
    assert "Already inside a system folder" in refused.stderr
    assert not (systems / "another-system").exists()


def test_headless_actions_include_new_folder_and_names():
    pytest.importorskip("textual")
    from actions import ACTIONS

    assert {"new-node", "new-folder", "new-system"} <= set(ACTIONS)
    command, _ = ACTIONS["new-node"].build({"name": "sensor1"})
    assert command[-1] == "sensor1"
    command, _ = ACTIONS["new-system"].build({"name": "home"})
    assert command[-1] == "home"


def test_file_editor_helpers_and_system_conf_routing(tmp_path):
    pytest.importorskip("textual")
    from app import IotMenu
    from screens.editor_picker_screen import EditorPickerScreen
    from screens.file_editor_screen import FileEditorScreen
    from screens.wifi_setup.wifi_setup_system_conf_screen import (
        WifiSetupSystemconf,
    )
    from textual.widgets import Input

    (tmp_path / "node.conf").write_text('board="Wemos D1 Mini"\ntopic="x"\n')
    (tmp_path / "setup.cpp").write_text("// empty\n")
    (tmp_path / "system.conf").write_text("# config\n")

    async def run():
        app = IotMenu(start_path=str(tmp_path))
        async with app.run_test() as pilot:
            await pilot.pause()
            app.push_screen(FileEditorScreen(tmp_path / "node.conf"))
            await pilot.pause()
            editor = app.screen
            assert editor.helper_kind == "boards"
            editor.action_editor_helper()
            await pilot.pause()
            picker = app.screen
            assert isinstance(picker, EditorPickerScreen)
            picker.query_one("#editor_filter", Input).value = "m5sticks3"
            await pilot.pause()
            await pilot.press("down", "enter")
            await pilot.pause()
            assert app.screen is editor
            assert 'board="m5sticks3"' in editor.editor.text

            app.pop_screen()
            await pilot.pause()
            app.push_screen(FileEditorScreen(tmp_path / "setup.cpp"))
            await pilot.pause()
            editor = app.screen
            assert editor.helper_kind == "commands"
            editor.action_editor_helper()
            await pilot.pause()
            picker = app.screen
            assert isinstance(picker, EditorPickerScreen)
            picker.dismiss("input(button1, D2);")
            await pilot.pause()
            assert "input(button1, D2);" in editor.editor.text

            app.pop_screen()
            await pilot.pause()
            app._open_file(tmp_path / "system.conf")
            await pilot.pause()
            assert isinstance(app.screen, WifiSetupSystemconf)

    asyncio.run(run())


def test_editor_revert_cancel_and_help(tmp_path):
    pytest.importorskip("textual")
    from app import IotMenu
    from screens.file_editor_screen import FileEditorScreen
    from screens.help_screen import HelpScreen

    path = tmp_path / "setup.cpp"
    path.write_text("// original\n")

    async def run():
        app = IotMenu(start_path=str(tmp_path))
        async with app.run_test() as pilot:
            await pilot.pause()
            assert app.ENABLE_COMMAND_PALETTE is False
            await pilot.press("?")
            await pilot.pause()
            assert isinstance(app.screen, HelpScreen)
            await pilot.press("escape")
            await pilot.pause()

            from screens.unsaved_changes_screen import UnsavedChangesScreen
            from textual.widgets import Button

            app.push_screen(FileEditorScreen(path))
            await pilot.pause()
            editor = app.screen
            editor.editor.load_text("// changed\n")
            editor.revert_file()
            assert editor.editor.text == "// original\n"
            assert not editor.is_dirty

            editor.editor.load_text("// changed\n")
            await pilot.press("escape")
            await pilot.pause()
            assert isinstance(app.screen, UnsavedChangesScreen)
            await pilot.press("escape")
            await pilot.pause()
            assert app.screen is editor
            assert editor.editor.text == "// changed\n"

            await pilot.press("escape")
            await pilot.pause()
            prompt = app.screen
            assert isinstance(prompt, UnsavedChangesScreen)
            prompt.query_one("#unsaved_discard", Button).press()
            await pilot.pause()
            assert not isinstance(app.screen, FileEditorScreen)
            assert path.read_text() == "// original\n"

            app._open_file(path)
            await pilot.pause()
            editor = app.screen
            assert editor.editor.text == "// original\n"
            editor.editor.load_text("// saved\n")
            await pilot.press("ctrl+s")
            await pilot.pause()
            assert path.read_text() == "// saved\n"
            assert not editor.is_dirty
            await pilot.press("escape")
            await pilot.pause()
            assert not isinstance(app.screen, FileEditorScreen)

            app._open_file(path)
            await pilot.pause()
            editor = app.screen
            editor.editor.load_text("// prompt saved\n")
            await pilot.press("escape")
            await pilot.pause()
            prompt = app.screen
            assert isinstance(prompt, UnsavedChangesScreen)
            prompt.query_one("#unsaved_save", Button).press()
            await pilot.pause()
            assert path.read_text() == "// prompt saved\n"
            assert not isinstance(app.screen, FileEditorScreen)

    asyncio.run(run())


def test_external_editor_returns_to_internal_editor(tmp_path, monkeypatch):
    pytest.importorskip("textual")
    import contextlib

    from app import IotMenu
    from screens.file_editor_screen import FileEditorScreen
    import screens.file_editor_screen as editor_module

    path = tmp_path / "setup.cpp"
    path.write_text("// original\n")

    async def run():
        app = IotMenu(start_path=str(tmp_path))
        monkeypatch.setattr(app, "suspend", lambda: contextlib.nullcontext())
        monkeypatch.setattr(
            editor_module.os,
            "system",
            lambda _command: path.write_text("// external\n") or 0,
        )
        async with app.run_test() as pilot:
            await pilot.pause()
            app.push_screen(FileEditorScreen(path))
            await pilot.pause()
            editor = app.screen
            editor.action_edit_external()
            await pilot.pause()
            assert app.screen is editor
            assert editor.editor.text == "// external\n"
            assert not editor.is_dirty

    asyncio.run(run())


def test_new_folder_new_node_and_new_system_screens(tmp_path, monkeypatch):
    pytest.importorskip("textual")
    from app import IotMenu
    from screens.advanced.new_folder_screen import NewFolder
    from screens.advanced.new_node_screen import NewNode
    from screens.advanced.system_template_screen import SystemTemplate
    from screens.wifi_setup.wifi_setup_system_conf_screen import (
        WifiSetupSystemconf,
    )
    from textual.widgets import Button, Input

    monkeypatch.setenv("IOTEMPOWER_ACTIVE", "yes")
    monkeypatch.setenv("IOTEMPOWER_ROOT", str(ROOT))
    systems = tmp_path / "iot-systems"
    system = systems / "demo"
    system.mkdir(parents=True)
    (system / "system.conf").write_text("# config\n")

    async def run():
        app = IotMenu(start_path=str(system))
        async with app.run_test() as pilot:
            await pilot.pause()
            app.push_screen(NewFolder(system))
            await pilot.pause()
            screen = app.screen
            screen.query_one("#name", Input).value = "sensors/outside"
            screen.query_one("#create_folder", Button).press()
            await pilot.pause()
            assert (system / "sensors/outside").is_dir()

            app.pop_screen()
            await pilot.pause()
            app.push_screen(NewNode(system))
            await pilot.pause()
            screen = app.screen
            screen.query_one("#name", Input).value = "node1"
            screen.query_one("#create_node", Button).press()
            await pilot.pause()
            assert (system / "node1" / "node.conf").is_file()

            app.pop_screen()
            await pilot.pause()
            app._load_path(systems)
            await pilot.pause()
            app.push_screen(SystemTemplate(systems))
            await pilot.pause()
            screen = app.screen
            screen.query_one("#name", Input).value = "new-home"
            screen.query_one("#template", Button).press()
            await pilot.pause()
            assert (systems / "new-home" / "system.conf").is_file()
            assert app.current_path == (systems / "new-home").resolve()
            assert isinstance(app.screen, WifiSetupSystemconf)

            app.pop_screen()
            await pilot.pause()
            app.push_screen(SystemTemplate(system))
            await pilot.pause()
            screen = app.screen
            assert screen.system_folder == system.resolve()
            assert screen.query_one("#template", Button).disabled
            screen.new_system()
            await pilot.pause()
            assert not (systems / "new-system").exists()

    asyncio.run(run())


def test_create_node_template_uses_name(tmp_path):
    system = tmp_path / "iot-systems" / "demo"
    system.mkdir(parents=True)
    env = os.environ.copy()
    env["IOTEMPOWER_ACTIVE"] = "yes"
    env["IOTEMPOWER_ROOT"] = str(ROOT)
    script = ROOT / "bin" / "create_node_template"

    result = subprocess.run(
        ["bash", str(script), "sensor-node"],
        cwd=system,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (system / "sensor-node" / "node.conf").is_file()
