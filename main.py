#!/usr/bin/env python3
"""Validate the bundled news-image entry and deliver it to the harness.

The entry image (entry.png) lives next to this script.  This program
checks that the image is exactly the one submitted with the entry -- a
1024x1024 RGB PNG whose bytes hash to the expected SHA-256 -- and then
writes a copy to the place the grading harness reads from.

Destinations are tried in order, and the first one that can be created
and written wins:

  1. $MAKEFUN_OUTPUT_DIR/entry.png
  2. $MAKEFUN_OUTPUT (used as a file path when it is set)
  3. /output/entry.png
  4. ./output/entry.png (relative to the working directory)
  5. a fresh per-entry directory under the system temp area

No destination is a fixed path inside a home directory, so the program
works the same on a read-only grading checkout as it does locally.

On success the program prints exactly one confirmation line on stdout.
Every problem is reported on stderr and the program exits non-zero.
"""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

# The image this entry is built around.  The digest below is the SHA-256
# of the entry.png shipped with the entry; if a single byte of the image
# changed, the digest would not match and the program refuses to run.
IMAGE_NAME = "entry.png"
EXPECTED_SHA256 = "054c35834194611eeef7a275b9b67293d50f6990a74b02dcf6dc5e1617842536"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_BIT_DEPTH = 8
EXPECTED_COLOR_TYPE = 2  # truecolour (RGB), no alpha channel
MAX_IMAGE_BYTES = 1024 * 1024

# The eight signature bytes every PNG file starts with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# A PNG file ends with the IEND chunk: zero-length payload, the four
# letters IEND, and the chunk's CRC.  The twelve bytes below are that
# whole trailing chunk.
IEND_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"

CONFIRMATION_LINE = "entry.png validated and written"


class EntryProblem(Exception):
    """Raised when the bundled image or the output location is unusable."""


def script_directory():
    """Directory holding this script (and therefore the entry image)."""
    return Path(__file__).resolve().parent


def load_entry_image():
    """Read the bundled entry.png and return its bytes.

    The image is looked for next to this script first, then in the
    working directory as a fallback.  A missing image is a hard error:
    there is nothing to validate or deliver without it.
    """
    candidates = [
        script_directory() / IMAGE_NAME,
        Path.cwd() / IMAGE_NAME,
    ]
    for candidate in candidates:
        if candidate.is_file():
            try:
                return candidate.read_bytes()
            except OSError:
                continue
    searched = ", ".join(str(path) for path in candidates)
    raise EntryProblem("entry.png not found (looked in: %s)" % searched)


def check_png_structure(data):
    """Check the bytes look like the expected 1024x1024 RGB PNG.

    The checks are, in order: the PNG signature, a long enough file to
    hold the header, the IHDR chunk with the expected dimensions, bit
    depth and colour type, and the IEND trailer at the very end.  The
    function raises EntryProblem naming the first thing that is wrong.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise EntryProblem("image does not start with the PNG signature")
    if len(data) < 29:
        raise EntryProblem("image is too short to hold a PNG header")
    if data[12:16] != b"IHDR":
        raise EntryProblem("first chunk is not IHDR")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    bit_depth = data[24]
    color_type = data[25]
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise EntryProblem(
            "image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    if bit_depth != EXPECTED_BIT_DEPTH:
        raise EntryProblem(
            "bit depth is %d, expected %d" % (bit_depth, EXPECTED_BIT_DEPTH)
        )
    if color_type != EXPECTED_COLOR_TYPE:
        raise EntryProblem(
            "colour type is %d, expected %d (RGB)"
            % (color_type, EXPECTED_COLOR_TYPE)
        )
    if not data.endswith(IEND_TRAILER):
        raise EntryProblem("image does not end with the IEND chunk")


def check_entry_image(data):
    """Run every content check on the image bytes.

    Size first (a cheap rejection), then the SHA-256 digest, then the
    PNG structure.  Only an image that passes all three is delivered.
    """
    if len(data) > MAX_IMAGE_BYTES:
        raise EntryProblem(
            "image is %d bytes, over the %d byte limit"
            % (len(data), MAX_IMAGE_BYTES)
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise EntryProblem("SHA-256 digest does not match the entry image")
    check_png_structure(data)


def destination_paths():
    """Yield the output locations to try, in preference order.

    Environment variables come first.  $MAKEFUN_OUTPUT_DIR names a
    directory; $MAKEFUN_OUTPUT names a file.  After those, the harness
    locations /output/entry.png and ./output/entry.png are tried, and
    finally a fresh directory under the system temp area, which always
    exists as a last resort on a writable filesystem.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        yield Path(output_dir) / IMAGE_NAME
    output_file = os.environ.get("MAKEFUN_OUTPUT", "").strip()
    if output_file:
        yield Path(output_file)
    yield Path("/output") / IMAGE_NAME
    yield Path.cwd() / "output" / IMAGE_NAME
    scratch = Path(tempfile.mkdtemp(prefix="news-image-20261127-"))
    yield scratch / IMAGE_NAME


def deliver(data):
    """Write the image bytes to the first usable destination.

    Each destination's parent directory is created if needed.  A
    destination that raises OSError is skipped and the next one is
    tried; if none of them works, the last error is reported.  After
    writing, the file is read back and its SHA-256 is compared with
    the expected digest, so a partial or corrupted write is caught
    instead of being silently delivered.  The chosen path is returned.
    """
    last_error = None
    failures = []
    for target in destination_paths():
        try:
            if target.parent != Path("."):
                target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            written = target.read_bytes()
            if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
                raise EntryProblem(
                    "read-back check failed for %s" % target
                )
            return target
        except OSError as exc:
            last_error = exc
            failures.append("%s: %s" % (target, exc))
            continue
    detail = "; ".join(failures) if failures else str(last_error)
    raise EntryProblem("no output location is writable: %s" % detail)


def main(argv):
    """Entry point: validate the image, deliver it, confirm on stdout."""
    if len(argv) > 1:
        print("error: this program takes no arguments", file=sys.stderr)
        return 2
    try:
        image_data = load_entry_image()
        check_entry_image(image_data)
        deliver(image_data)
    except EntryProblem as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print(CONFIRMATION_LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
