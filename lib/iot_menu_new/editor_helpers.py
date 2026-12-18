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


OBSOLETE_MARKERS = re.compile(
    r"\b(obsolete|deprecated|do not use|inaccessible|legacy)\b",
    re.IGNORECASE,
)


def _nearby_context(lines: list[str], block_start: int, limit: int = 5) -> str:
    context: list[str] = []
    index = block_start - 1
    while index >= 0 and len(context) < limit:
        stripped = lines[index].strip()
        index -= 1
        if not stripped or stripped.startswith(".."):
            continue
        if re.fullmatch(r"[=\-~^\"']+", stripped):
            continue
        context.append(stripped)
    return "\n".join(reversed(context))


def _has_code(snippet: str) -> bool:
    without_comments = re.sub(r"/\*.*?\*/", "", snippet, flags=re.DOTALL)
    without_comments = re.sub(r"//[^\n]*", "", without_comments)
    return bool(without_comments.strip())


def _split_snippets(block: str) -> list[str]:
    snippets: list[str] = []
    current: list[str] = []
    depth = 0

    def flush() -> None:
        nonlocal current
        snippet = "\n".join(current).strip()
        if (
            snippet
            and _has_code(snippet)
            and not OBSOLETE_MARKERS.search(snippet)
        ):
            snippets.append(snippet)
        current = []

    block_lines = block.splitlines()
    for index, line in enumerate(block_lines):
        if not line.strip():
            next_line = ""
            lookahead = index + 1
            while lookahead < len(block_lines) and not block_lines[lookahead].strip():
                lookahead += 1
            if lookahead < len(block_lines):
                next_line = block_lines[lookahead].strip()
            if depth == 0 and not next_line.startswith((".", ")", "}")):
                flush()
            else:
                current.append("")
            continue
        current.append(line)
        code = line.split("//", 1)[0]
        depth += code.count("{") + code.count("(")
        depth -= code.count("}") + code.count(")")
        depth = max(depth, 0)
    flush()
    return snippets


def _doc_examples(text: str) -> list[str]:
    lines = text.splitlines()
    blocks = _code_blocks(text)
    if not blocks:
        return []
    example_heading = None
    for index, line in enumerate(lines):
        if line.strip().lower() in ("example", "examples"):
            example_heading = index
            break
    snippets: list[str] = []
    for start, block in blocks:
        context = _nearby_context(lines, start)
        if OBSOLETE_MARKERS.search(context):
            continue
        if example_heading is not None:
            if start <= example_heading:
                continue
        elif not re.search(r"\bexamples?\b", context, re.IGNORECASE):
            continue
        for snippet in _split_snippets(block):
            if snippet not in snippets:
                snippets.append(snippet)
    if not snippets:
        snippets = [part for start, block in blocks[:1] for part in _split_snippets(block)]
    return snippets


def command_examples(root: Path | None = None) -> list[tuple[str, str]]:
    """Return sorted ``(command_name, example_snippet)`` pairs."""
    base = Path(root or ROOT)
    commands_doc = base / "doc" / "node_help" / "commands.rst"
    try:
        entries_text = commands_doc.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    docs_dir = commands_doc.parent
    cache: dict[Path, list[str]] = {}
    examples: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for line in entries_text.splitlines():
        match = re.match(r"-\s+`([^`]+)\s+<([^>]+)>`_", line.strip())
        if not match:
            continue
        name, relative_doc = match.groups()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", name):
            name = Path(relative_doc).stem
        doc_path = docs_dir / relative_doc
        if doc_path not in cache:
            try:
                cache[doc_path] = _doc_examples(
                    doc_path.read_text(encoding="utf-8", errors="replace")
                )
            except OSError:
                cache[doc_path] = []
        for snippet in cache[doc_path]:
            if (name, snippet) not in seen:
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
