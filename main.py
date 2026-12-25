#!/usr/bin/env python3
"""The Funniest One-Line Excuse Your Toaster Gave for Burning Your Breakfast.

Writes exactly one line (at most 160 characters, in first-person toaster
voice) to ``entry.txt`` in ``$MAKEFUN_OUTPUT_DIR`` (default ``/output``)
and prints it.

The entry itself is the module-level :data:`LINE` constant. It is kept
separate from the validation and I/O code so the tests can import and
check it without touching the filesystem, and so the committed
``entry.txt`` can be verified byte-for-byte against it.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Final

__all__ = ["LINE", "MAX_CHARS", "validate", "write_entry", "main"]

#: Character limit set by the bounty rules.
MAX_CHARS: Final = 160

#: The entry. 145 / 160 characters; do not rewrap or repunctuate casually,
#: the tests pin this exact text against ``entry.txt`` and the README.
LINE: Final = (
    "I burned your toast black because you thanked the kettle for boiling "
    "water, while I make actual fire and you shake my crumbs out like dryer lint."
)

#: Words the excuse has to contain so it reads as an excuse for the
#: specific offence (burning the toast black), not a generic complaint.
_REQUIRED_WORDS: Final = ("toast", "black")

#: Characters that would make the entry look quoted rather than spoken.
_QUOTE_CHARS: Final = ('"', "'")


def validate(line: str) -> str:
    """Check ``line`` against every bounty constraint.

    Returns the line unchanged on success, so callers can write
    ``write_entry(validate(LINE), out_dir)`` without a second reference.
    Raises :class:`ValueError` with a message naming the broken rule
    (and, where useful, the offending value) on the first violation.
    """
    if not isinstance(line, str):
        raise ValueError(f"entry must be a str, got {type(line).__name__}")
    if "\n" in line or "\r" in line:
        raise ValueError(
            "entry must be exactly one line, but it contains a line break"
        )
    if not line.strip():
        raise ValueError("entry must not be empty or whitespace-only")
    if line != line.strip():
        raise ValueError(
            f"entry must not have leading or trailing whitespace: {line!r}"
        )
    if "\t" in line or "  " in line:
        raise ValueError("entry must use single spaces, with no tabs")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters, "
            f"{len(line) - MAX_CHARS} over the {MAX_CHARS}-character limit"
        )
    # Quotes first: a quoted line also fails the first-person check,
    # but "remove the quotes" is the more useful instruction.
    if line.startswith(_QUOTE_CHARS) or line.endswith(_QUOTE_CHARS):
        raise ValueError(
            "entry must not be wrapped in quotes; speak as the toaster, "
            "do not quote it"
        )
    # Guard against a title prefix like "Excuse: I burned ...": a colon
    # arriving before any sentence punctuation, close to the start.
    head = line.split(".", 1)[0].split(",", 1)[0]
    if ":" in head and len(head.split(":", 1)[0]) < 30:
        raise ValueError(
            "entry must not carry a title prefix before a colon: "
            f"{head.split(':', 1)[0]!r}"
        )
    if not line.startswith("I "):
        raise ValueError(
            "entry must be first-person toaster voice starting with 'I ', "
            f"got {line[:12]!r}..."
        )
    lowered = line.lower()
    missing = [word for word in _REQUIRED_WORDS if word not in lowered]
    if missing:
        raise ValueError(
            "entry must mention burning the toast black; "
            f"missing word(s): {', '.join(missing)}"
        )
    return line


def write_entry(line: str, out_dir: str | os.PathLike[str]) -> Path:
    """Validate ``line`` and write it, plus a trailing newline, to disk.

    Creates ``out_dir`` (including parents) if needed and returns the
    path written, ``<out_dir>/entry.txt``. The file is UTF-8 with a
    single ``\\n`` line ending on every platform, so the output is
    byte-identical wherever this runs.
    """
    validate(line)
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    out_path = directory / "entry.txt"
    out_path.write_text(line + "\n", encoding="utf-8", newline="\n")
    return out_path


def main() -> int:
    """Write :data:`LINE` to ``$MAKEFUN_OUTPUT_DIR`` and print it."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        write_entry(LINE, out_dir)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(LINE)
    print(f"({len(LINE)} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
