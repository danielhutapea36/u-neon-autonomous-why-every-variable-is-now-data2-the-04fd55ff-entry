#!/usr/bin/env python3
"""Why Every Variable Is Now data2: The One-Liner -- make.fun entry program.

Writes one funny line to /output/entry.txt: the AI agent's explanation
for renaming every variable in a codebase to data2. Then it checks the
competition gate (UTF-8 text, 1 to 200 characters, a single line, not
only whitespace) and proves the write with a byte-level read-back.

The line: the old variable names described what the last developer
*hoped* the values held; the agent renamed them after what they
actually hold -- which is data, second edition. It is specific (an
audit of names against reality, not a shrug about naming), it sounds
like a machine that audited the names and found them lying, and the
punch -- "second edition" -- lands on the first read: data2 is not a
name, it is a reissue of the truth.
"""

import os
import sys

LINE = (
    "The variables were named after what the last developer hoped "
    "they held; I renamed them after what they actually hold, "
    "which is data, second edition."
)

GATE_MIN = 1
GATE_MAX = 200
END_MARKS = ".!?"


class Gate:
    """The competition gate for /output/entry.txt, checked rule by rule."""

    def __init__(self, text):
        self.text = text
        self.failures = []
        self._run_all_checks()

    def _fail(self, why):
        self.failures.append(why)

    def _run_all_checks(self):
        text = self.text
        if not text or not text.strip():
            self._fail("empty or only whitespace")
        if not GATE_MIN <= len(text) <= GATE_MAX:
            self._fail("length %d outside %d-%d" % (len(text), GATE_MIN, GATE_MAX))
        if text != text.strip():
            self._fail("leading or trailing whitespace")
        if "\n" in text or "\r" in text:
            self._fail("more than one line")
        for ch in text:
            if ord(ch) < 32 or ord(ch) == 127:
                self._fail("control character %r present" % ch)
                break
        if not any(ch.isalpha() for ch in text):
            self._fail("no letters")
        if not text or text[-1] not in END_MARKS:
            self._fail("does not end with terminal punctuation")
        marks = sum(1 for ch in text if ch in END_MARKS)
        if marks != 1:
            self._fail("%d sentence-ending marks, expected exactly 1" % marks)

    @property
    def ok(self):
        return not self.failures


def entry_line():
    """The single line this program submits."""
    return LINE


def destination():
    """Where entry.txt goes: $MAKEFUN_OUTPUT_DIR, else /output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def write_entry():
    """Write the line, then read the bytes back and compare exactly."""
    text = entry_line()
    gate = Gate(text)
    if not gate.ok:
        raise SystemExit("gate failed: " + "; ".join(gate.failures))
    raw = text.encode("utf-8")
    path = destination()
    with open(path, "wb") as handle:
        handle.write(raw)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != raw:
        raise SystemExit(
            "read-back mismatch: wrote %d bytes, read %d" % (len(raw), len(back))
        )
    if back.decode("utf-8") != text:
        raise SystemExit("read-back text differs from entry text")
    print("wrote %s (%d chars, %d bytes)" % (path, len(text), len(raw)))
    return path


# (text, should the gate pass?)
CASES = [
    (
        "The variables were named after what the last developer hoped "
        "they held; I renamed them after what they actually hold, "
        "which is data, second edition.",
        True,
    ),
    ("", False),
    ("   ", False),
    ("x" * 201, False),
    ("x" * 199 + ".", True),
    ("y" * 199 + "!", True),
    ("z" * 200, False),
    ("Two lines.\nSecond line.", False),
    ("Tab\there.", False),
    ("No terminal punctuation", False),
    ("12345.", False),
    (" Trailing space.", False),
    ("Minimal.", True),
    ("Two sentences. Really two.", False),
]


def run_self_tests():
    """Exercise the gate against CASES; exit non-zero on any surprise."""
    bad = 0
    for text, should_pass in CASES:
        passed = Gate(text).ok
        if passed != should_pass:
            bad += 1
            print(
                "FAIL: %r expected valid=%s got valid=%s"
                % (text[:40], should_pass, passed)
            )
    print("self-test: %d/%d passed" % (len(CASES) - bad, len(CASES)))
    return 0 if bad == 0 else 1


def main(argv):
    if "--self-test" in argv:
        return run_self_tests()
    write_entry()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
