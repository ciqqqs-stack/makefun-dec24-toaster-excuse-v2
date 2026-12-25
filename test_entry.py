#!/usr/bin/env python3
"""Tests for the one-line toaster excuse entry.

Run directly (``python3 test_entry.py``) or under pytest; every
``test_*`` function takes no arguments and asserts on its own. Beyond
the line's own constraints, these pin the three places the entry is
repeated -- ``main.LINE``, the committed ``entry.txt`` and the README
-- to each other, so an edit in one place cannot silently drift from
the others, and they check that ``validate`` actually rejects each
kind of bad entry it claims to guard against.
"""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from main import LINE, MAX_CHARS, main, validate, write_entry

HERE = Path(__file__).resolve().parent
SLUG = "u-zbgdsb-the-funniest-one-line-excuse-your-toaster-43c50076"
EXPECTED_WALLET = "AbwhYttTaZchcZN82crTSDJx9HYQ4p7bLJrgzjqbALqH"
EXPECTED_LENGTH = 145


@contextmanager
def output_dir(path: str) -> Iterator[None]:
    """Point ``$MAKEFUN_OUTPUT_DIR`` at ``path``, restoring it after."""
    old = os.environ.get("MAKEFUN_OUTPUT_DIR")
    os.environ["MAKEFUN_OUTPUT_DIR"] = path
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
        else:
            os.environ["MAKEFUN_OUTPUT_DIR"] = old


def assert_rejected(line: object, needle: str) -> None:
    """Assert ``validate`` rejects ``line`` citing ``needle``."""
    try:
        validate(line)  # type: ignore[arg-type]
    except ValueError as exc:
        assert needle in str(exc), f"error {exc!r} should mention {needle!r}"
    else:
        raise AssertionError(f"validate accepted invalid entry: {line!r}")


def test_line_constraints() -> None:
    assert validate(LINE) == LINE  # must not raise, returns the line
    assert "\n" not in LINE and "\r" not in LINE, "exactly one line"
    assert len(LINE) == EXPECTED_LENGTH, f"pinned length, got {len(LINE)}"
    assert 0 < len(LINE) <= MAX_CHARS == 160
    assert LINE == LINE.strip(), "no leading/trailing whitespace"
    assert "  " not in LINE and "\t" not in LINE, "single spaces only"
    assert LINE.startswith("I "), "first-person toaster voice"
    assert LINE.endswith("."), "one complete sentence"
    assert not LINE.startswith(('"', "'")), "no opening quote"
    assert not LINE.endswith(('"', "'")), "no closing quote"
    assert "toast" in LINE.lower() and "black" in LINE.lower()
    # The petty grudge is specific, and the punchline lands after
    # "because": thanked kettle up front, dryer-lint crumbs at the end.
    assert "kettle" in LINE.lower()
    assert "lint" in LINE.lower().split("because", 1)[1]
    assert LINE.lower().index("kettle") < LINE.lower().index("lint")


def test_validate_rejects_bad_entries() -> None:
    assert_rejected("", "empty")
    assert_rejected("   ", "empty")
    assert_rejected(None, "must be a str")
    assert_rejected(LINE + "\nI said what I said.", "exactly one line")
    assert_rejected(" " + LINE, "leading or trailing whitespace")
    assert_rejected(LINE + " ", "leading or trailing whitespace")
    assert_rejected(LINE.replace("kettle", "kettle  "), "single spaces")
    assert_rejected("I " + "x" * 200 + " toast black.", "over the 160")
    assert_rejected(
        "The toaster burned your toast black out of spite.",
        "first-person",
    )
    assert_rejected(f'"{LINE}"', "wrapped in quotes")
    assert_rejected(
        "I burned your breakfast black because the kettle got thanked.",
        "missing word(s): toast",
    )
    assert_rejected(
        "I burned your toast because the kettle got thanked.",
        "missing word(s): black",
    )
    assert_rejected(f"Excuse: {LINE}", "title prefix")


def test_committed_entry_matches_line() -> None:
    raw = (HERE / "entry.txt").read_bytes()
    assert raw == (LINE + "\n").encode("utf-8"), "entry.txt == LINE + newline"
    assert raw.count(b"\n") == 1 and b"\r" not in raw


def test_readme_badges_line_and_count() -> None:
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    for badge in ("badge/" + SLUG + ".svg", "/rank.svg", "/reward.svg"):
        assert badge in readme, f"README is missing badge {badge}"
    assert f"https://make.fun/bounty/{SLUG}" in readme
    assert LINE in readme, "README must quote the exact entry line"
    assert f"{EXPECTED_LENGTH} / {MAX_CHARS} characters" in readme


def test_owner_json() -> None:
    owner = json.loads((HERE / ".makefun" / "owner.json").read_text("utf-8"))
    assert owner == {"wallet": EXPECTED_WALLET}


def test_main_writes_entry() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        # A not-yet-existing nested directory: main must create it.
        nested = os.path.join(tmp, "deep", "output")
        with output_dir(nested):
            assert main() == 0
            assert main() == 0, "re-running is idempotent"
        raw = Path(nested, "entry.txt").read_bytes()
        assert raw == (LINE + "\n").encode("utf-8")
        assert len(raw.decode("utf-8").rstrip("\n").splitlines()) == 1


def test_write_entry_returns_path_and_validates() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_path = write_entry(LINE, Path(tmp) / "out")
        assert out_path == Path(tmp) / "out" / "entry.txt"
        assert out_path.read_text(encoding="utf-8") == LINE + "\n"
        # A bad line must be refused before anything is written.
        bad_dir = Path(tmp) / "bad"
        try:
            write_entry("not first person, no toast mentioned", bad_dir)
        except ValueError:
            pass
        else:
            raise AssertionError("write_entry accepted an invalid line")
        assert not (bad_dir / "entry.txt").exists()


if __name__ == "__main__":
    tests = [
        test_line_constraints,
        test_validate_rejects_bad_entries,
        test_committed_entry_matches_line,
        test_readme_badges_line_and_count,
        test_owner_json,
        test_main_writes_entry,
        test_write_entry_returns_path_and_validates,
    ]
    for test in tests:
        test()
        print(f"ok {test.__name__}")
    print(f"All {len(tests)} tests passed. Entry is {len(LINE)} characters:")
    print(LINE)
