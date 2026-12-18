"""Helpers for the built-in Textual file editor.

Command examples are read from ``doc/node_help/commands.rst`` and the linked
command pages. Board names are read from the PlatformIO environments in
``lib/node_types/esp/platformio.ini``.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _code_blocks(text: str) -> list[tuple[int, str]]:
    """Return ``(line_number, block)`` for each ``.. code-block:: cpp``."""
    lines = text.splitlines()
    blocks: list[tuple[int, str]] = []
    index = 0
    while index < len(lines):
        match = re.match(r"^(\s*)\.\.\s+code-block::\s*cpp\s*$", lines[index])
        if not match:
            index += 1
            continue
        start = index
        base_indent = len(match.group(1))
        index += 1
        while index < len(lines) and (
            not lines[index].strip() or lines[index].lstrip().startswith(":")
        ):
            index += 1
        chunk: list[str] = []
        while index < len(lines):
            line = lines[index]
            if not line.strip():
                chunk.append("")
            elif len(line) - len(line.lstrip()) > base_indent:
                chunk.append(line)
            else:
                break
            index += 1
        indents = [len(line) - len(line.lstrip()) for line in chunk if line.strip()]
        cut = min(indents) if indents else 0
        block = "\n".join(line[cut:] if line.strip() else "" for line in chunk).strip()
        if block:
            blocks.append((start, block))
    return blocks


def _example_snippet(text: str) -> str:
    blocks = _code_blocks(text)
    if not blocks:
        return ""
    heading = None
    for index, line in enumerate(text.splitlines()):
        if line.strip().lower() in ("example", "examples"):
            heading = index
            break
    if heading is not None:
        for start, block in blocks:
            if start > heading:
                return block
    return blocks[0][1]


def command_examples(root: Path | None = None) -> list[tuple[str, str]]:
    """Return sorted ``(command_name, example_snippet)`` pairs."""
    base = Path(root or ROOT)
    commands_doc = base / "doc" / "node_help" / "commands.rst"
    try:
        entries_text = commands_doc.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    docs_dir = commands_doc.parent
    cache: dict[Path, str] = {}
    examples: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for line in entries_text.splitlines():
        match = re.match(r"-\s+`([^`]+)\s+<([^>]+)>`_", line.strip())
        if not match:
            continue
        name, relative_doc = match.groups()
        doc_path = docs_dir / relative_doc
        if doc_path not in cache:
            try:
                cache[doc_path] = doc_path.read_text(
                    encoding="utf-8", errors="replace"
                )
            except OSError:
                cache[doc_path] = ""
        snippet = _example_snippet(cache[doc_path])
        if snippet and (name, snippet) not in seen:
            seen.add((name, snippet))
            examples.append((name, snippet))
    return sorted(examples, key=lambda item: item[0].casefold())


def available_boards(root: Path | None = None) -> list[str]:
    """Return the board identifiers defined as PlatformIO environments."""
    ini_path = (
        Path(root or ROOT)
        / "lib"
        / "node_types"
        / "esp"
        / "platformio.ini"
    )
    try:
        text = ini_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    boards = re.findall(r"(?m)^\[env:([^\]]+)\]\s*$", text)
    return sorted(set(boards), key=str.casefold)


def set_board(text: str, board: str) -> str:
    """Replace the active ``board=`` line, or append one when missing."""
    line = f'board="{board}"'
    pattern = re.compile(r"(?m)^[ \t]*board[ \t]*=.*$")
    if pattern.search(text):
        return pattern.sub(lambda _: line, text, count=1)
    if not text:
        return line + "\n"
    separator = "" if text.endswith("\n") else "\n"
    return f"{text}{separator}{line}\n"
