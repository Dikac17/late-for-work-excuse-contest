#!/usr/bin/env python3
"""Write one late-for-work excuse line to /output/entry.txt.

Entry for make.fun "One Line Only: The Late-for-Work Excuse Contest"
(slug u-kreutzx-one-line-only-the-late-for-work-excuse-83242b40).

Python 3.13, standard library only. Deterministic: the same single line
on every run, with no trailing newline, inside the 1-120 character gate.

The write is done directly with open()/write() followed by an explicit
os.chmod(path, 0o644) -- never via a temp file + rename, so the grader
always sees a world-readable file. After writing, the file is read back
and verified byte-for-byte before the program reports success.
"""

import os
import sys

LINE = (
    "Sorry I'm late \u2014 I took the stairs to get fit and got "
    "overtaken by a man with a Zimmer frame."
)

OUTPUT_DIR = "/output"
OUTPUT_FILENAME = "entry.txt"
MAX_CHARS = 120
EXPECTED_MODE = 0o644


def validate_line(line):
    """Return the line unchanged if it is a valid single-line entry.

    A valid entry is non-blank, contains no line breaks at all, and fits
    the contest's 1-120 character gate. Anything else is a bug in this
    program, not a runtime condition, so it fails loudly.
    """
    if not isinstance(line, str):
        raise ValueError("entry line must be a str, got %s" % type(line).__name__)
    if not line or not line.strip():
        raise ValueError("entry line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must contain no newline or carriage return")
    if line != line.strip():
        raise ValueError("entry line must not start or end with whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "entry line is %d chars, over the %d limit" % (len(line), MAX_CHARS)
        )
    return line


def output_path():
    """Resolve the output file path, honouring OUTPUT_DIR if set."""
    directory = os.environ.get("OUTPUT_DIR") or OUTPUT_DIR
    if not directory:
        raise ValueError("OUTPUT_DIR must not be empty")
    return os.path.join(directory, OUTPUT_FILENAME)


def write_entry(line, path):
    """Write the line directly (no temp file) and make it world-readable."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    os.chmod(path, EXPECTED_MODE)
    return path


def verify_entry(line, path):
    """Read the file back and prove it is exactly what was intended.

    Checks, in order: the file exists and is a regular file, its bytes
    decode as UTF-8 and match the entry exactly (so no trailing newline
    or encoding surprise slipped in), its length is inside the contest
    gate, and its permission bits are 0644 so the grader can read it.
    Raises ValueError/OSError with a specific message on any mismatch.
    """
    if not os.path.isfile(path):
        raise ValueError("output file missing after write: %s" % path)
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("output file is not valid UTF-8: %s" % exc) from exc
    if text != line:
        raise ValueError(
            "output mismatch: file holds %d bytes, expected %d bytes "
            "for the entry line" % (len(raw), len(line.encode("utf-8")))
        )
    if text.endswith("\n") or text.endswith("\r"):
        raise ValueError("output file must not end with a newline")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "output file is %d chars, outside the 1-%d gate"
            % (len(text), MAX_CHARS)
        )
    mode = os.stat(path).st_mode & 0o777
    if mode != EXPECTED_MODE:
        raise ValueError(
            "output file mode is %03o, expected %03o" % (mode, EXPECTED_MODE)
        )
    return len(raw)


def main():
    try:
        line = validate_line(LINE)
        path = write_entry(line, output_path())
    except (ValueError, OSError) as exc:
        print("error: failed to write entry: %s" % exc, file=sys.stderr)
        return 1
    try:
        byte_count = verify_entry(line, path)
    except (ValueError, OSError) as exc:
        print("error: post-write verification failed: %s" % exc, file=sys.stderr)
        return 2
    print(
        "wrote %d chars (%d bytes) to %s, verified byte-identical, mode 0644"
        % (len(line), byte_count, path)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
