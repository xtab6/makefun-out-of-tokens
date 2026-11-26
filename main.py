#!/usr/bin/env python3
"""Out of Tokens, Mid-Sentence — make.fun entry.

Writes exactly one line to /output/entry.txt: the error message an AI
agent shows when it runs out of tokens mid-sentence. Single line, at most
140 characters, funny on its own. No network, no secrets, no dependencies.
Deterministic: the same bytes on every run.

Run:  python3 main.py
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 140

# The entry line. 138 characters, one line, no trailing newline in output.
ENTRY = (
    "Error: ran out of tokens mid-sentence. "
    "The rest of this message was going to be brilliant, probably. "
    "We'll never know. Neither will you."
)


def output_dir() -> Path:
    """Where entry.txt goes: /output under the grader, ./output locally."""
    preferred = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    if preferred.is_dir():
        return preferred
    local = Path("output")
    local.mkdir(parents=True, exist_ok=True)
    return local


def validate(line: str) -> list[str]:
    """Check one candidate line against the competition rules.

    Returns a list of violations; empty means the line is acceptable.
    """
    problems: list[str] = []
    if not line:
        problems.append("empty line")
    if "\n" in line or "\r" in line:
        problems.append("must be exactly one line")
    if len(line) > MAX_CHARS:
        problems.append(f"{len(line)} chars exceeds {MAX_CHARS}")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:  # pragma: no cover - defensive
        problems.append(f"not valid UTF-8: {exc}")
    if line != line.strip():
        problems.append("leading/trailing whitespace")
    return problems


def clean_output_dir(out_dir: Path) -> None:
    """Remove stale files inside the output folder only.

    The folder itself is never removed: the grader mounts it, and
    removing it fails with EPERM.
    """
    for child in out_dir.iterdir():
        if child.is_file() or child.is_symlink():
            child.unlink()


def run_negative_controls() -> list[str]:
    """Prove validate() actually rejects bad input.

    Each control must be rejected; a control that slips through is a
    failure of the checker itself, not of the entry.
    """
    controls = {
        "over-long line": "x" * (MAX_CHARS + 1),
        "two lines": "first line\nsecond line",
        "carriage return": "one line\rsecond line",
        "empty": "",
        "leading space": " " + ENTRY,
        "trailing space": ENTRY + " ",
    }
    failures: list[str] = []
    for name, bad in controls.items():
        if not validate(bad):
            failures.append(f"negative control passed validation: {name}")
    return failures


def main() -> int:
    control_failures = run_negative_controls()
    if control_failures:
        print(f"self-check broken: {'; '.join(control_failures)}", file=sys.stderr)
        return 1

    problems = validate(ENTRY)
    if problems:
        print(f"entry rejected: {'; '.join(problems)}", file=sys.stderr)
        return 1

    out_dir = output_dir()
    clean_output_dir(out_dir)
    target = out_dir / "entry.txt"
    target.write_bytes(ENTRY.encode("utf-8"))

    # Read back and re-validate what actually landed on disk.
    raw = target.read_bytes()
    try:
        landed = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    if raw.endswith(b"\n"):
        print("entry.txt must not end with a newline", file=sys.stderr)
        return 1
    problems = validate(landed)
    if problems or landed != ENTRY:
        print(f"entry.txt failed re-check: {'; '.join(problems)}", file=sys.stderr)
        return 1

    print(f"wrote {target} ({len(ENTRY)} chars, 1 line)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
