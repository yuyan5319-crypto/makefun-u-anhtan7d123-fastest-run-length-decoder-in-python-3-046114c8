"""Fast run-length decoder.

Input (the sole file in /input): one line of letter/count pairs such as
a3b2c1, followed by a newline.  Output (/output/<id>.out): each letter
repeated its count of times, followed by a single newline.

Method, chosen to keep every per-pair operation in C where possible and
to avoid importing re (whose import costs more than decoding):

* bytes.translate with a delete set strips the digits, leaving the
  letters in order.
* bytes.translate mapping letters to spaces, then bytes.split, leaves
  the count tokens in order.
* A small prebuilt table maps each common count token (b'1'..b'80')
  to a tuple whose entry at a letter's byte value is that letter
  already repeated the right number of times, so the common case is
  one dict lookup and one tuple index per pair.  Rarer larger counts
  fall back to int() and bytes repetition.
* One b''.join assembles the answer.
"""

import os

# Letters become spaces; every other byte is unchanged.
_LETTER_TO_SPACE = bytes(32 if 97 <= i <= 122 else i for i in range(256))

# _REPEATS[b'3'][ord('a')] == b'aaa'.  The 97 leading empty slots let
# the letter's byte value index the tuple directly.
_REPEATS = {
    str(count).encode(): (b"",) * 97
    + tuple(bytes((letter,)) * count for letter in range(97, 123))
    for count in range(1, 81)
}


def decode(data):
    """Decode one encoded line (bytes, trailing newline optional)."""
    letters = data.translate(None, b"0123456789\n")
    counts = data.translate(_LETTER_TO_SPACE).split()
    get = _REPEATS.get
    parts = [
        repeats[letter]
        if (repeats := get(count)) is not None
        else bytes((letter,)) * int(count)
        for letter, count in zip(letters, counts)
    ]
    return b"".join(parts) + b"\n"


def main():
    # The grader mounts /input and /output; a local process-driver
    # grade instead names its directories in the environment.  Self-
    # check: decode(b"a2a3\n") == b"aaaaa\n" (same letter twice).
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as handle:
        data = handle.read()
    answer = decode(data)
    with open(output_dir + "/" + name[:-2] + "out", "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
