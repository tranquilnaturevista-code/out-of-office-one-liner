#!/usr/bin/env python3
"""Out-of-Office One-Liner Showdown - entry program.

Writes one out-of-office auto-reply line to /output/entry.txt
(or $OUTPUT_DIR/entry.txt for local testing).

Candidates considered, judged in the brief's order - (1) a line a
person would really set as an auto-reply, (2) warm and human on
first read, (3) dry or silly laugh without meanness or strain,
(4) a specific voice rather than a template, (5) readable at a
glance on a phone:

1. "Thanks for writing - I'm away until Monday, teaching my dad
   to text; expect my reply, possibly in all caps." (107 chars
   with an em dash)
   - Warm and specific, and the all-caps turn is a real laugh,
     but teaching Dad to text is a slightly contrived reason to
     be away from work, so it loses a little on realism.
2. "I'm away this week learning to make my grandmother's soup
   properly; replies resume when it tastes right." (104 chars)
   - The warmest of the set and very specific, but it gives the
     sender no return day, which a real auto-reply owes them.
3. "Away until Tuesday, moving house - currently living out of
   a box labelled 'miscellaneous'." (90 chars)
   - Dry and relatable, but the laugh is at the author's own
     chaos and the warmth is thinner than the winner's.
4. "Away until Thursday, at my sister's wedding - I will return
   with cake opinions and your answer." (95 chars)
   - Specific and cheerful, though "cake opinions" reaches a
     little for its joke.
5. Chosen: the wedding line below. Getting married is a reason
   anyone would really set an auto-reply for, "Thanks for
   writing" acknowledges the sender so the absent colleague
   still feels present, Monday tells them when to expect a
   reply, and "a slightly different person" lands the dry,
   understated laugh in the final words without straining.
   One sentence, plain words, nothing to unpack on a phone.

The program validates the line against the competition gate
before writing: UTF-8 text, 1-120 characters, not only
whitespace, a single line.
"""

import os
import sys

LINE = (
    "Thanks for writing \u2014 I'm away getting married this week; "
    "I'll reply Monday as a slightly different person."
)

GATE_MIN = 1
GATE_MAX = 120


def gate_problems(text):
    """Return a list of gate failures for text ([] means it passes)."""
    problems = []
    if not text.strip():
        problems.append("entry is blank or only whitespace")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if not GATE_MIN <= len(text) <= GATE_MAX:
        problems.append(
            "entry is %d characters, gate needs %d-%d"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        problems.append("entry contains control characters")
    return problems


def main():
    problems = gate_problems(LINE)
    if problems:
        for problem in problems:
            print("gate failure: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Byte-exact read-back: text mode would translate newlines and
    # could hide a stray BOM or trailing newline, so compare the
    # raw UTF-8 bytes on disk against the chosen line instead.
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != LINE.encode("utf-8"):
        print("entry on disk differs from the chosen line", file=sys.stderr)
        return 1
    try:
        written = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        print("entry on disk is not valid UTF-8", file=sys.stderr)
        return 1
    problems = gate_problems(written)
    if problems:
        for problem in problems:
            print("gate failure on disk: %s" % problem, file=sys.stderr)
        return 1

    print(
        "Wrote entry.txt: %d characters (%d bytes)"
        % (len(written), len(written.encode("utf-8")))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
