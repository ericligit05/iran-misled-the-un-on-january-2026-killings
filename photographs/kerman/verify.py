"""Locate the square of the February 2025 photograph used in later publications.

Read local files listed in sources.csv. No network access or image output.
"""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import statistics
import sys
from zipfile import ZipFile

from PIL import Image
from pypdf import PdfReader


# The complete investigator set shares four embassy files between comparisons.
def resolve_source(folder, name):
    aliases = {"legal-fa.pdf": "rome-fa.pdf", "legal-en.pdf": "rome-en.pdf",
               "helsinki.pdf": "helsinki.pdf", "legal-lahore.pdf": "lahore-fa.pdf"}
    if name in aliases and not (folder / name).exists():
        return folder / "editions" / aliases[name]
    return folder / name


def checked(folder, name):
    with Path(__file__).with_name("sources.csv").open(encoding="utf-8") as stream:
        expected, = (row["sha256"] for row in csv.DictReader(stream) if row["file"] == name)
    raw = resolve_source(folder, name).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Different file from cited edition: {name}")
    return raw


def photo(folder, name, page=None, key=None):
    raw = checked(folder, name)
    if page is not None:
        pdf = PdfReader(BytesIO(raw))
        entry = pdf.pages[page - 1]["/Resources"]["/XObject"][key]
        if entry["/Filter"] != "/DCTDecode" or entry["/Subtype"] != "/Image":
            raise ValueError("Expected one embedded JPEG stream")
        raw = entry.get_data()
    elif key is not None:
        with ZipFile(BytesIO(raw)) as archive:
            raw = archive.read(key)
    return raw


def locate(wide, target):
    """Compare corresponding RGB values on a regular grid, without modifying the files."""
    side = wide.height
    if wide.mode != "RGB" or target.mode != "RGB" or wide.size != (1020, 463):
        raise ValueError("Unexpected image format")
    ref = wide.load()
    other = target.load()

    def position(i, size):
        return ((2 * i + 1) * size) // (2 * side)

    def error_at(offset, points):
        total = 0
        for x, y, r, g, b in points:
            a, c, d = ref[x + offset, y]
            total += abs(r - a) + abs(g - c) + abs(b - d)
        return total / (3 * len(points))

    def samples(axis):
        return [(x, y, *other[position(x, target.width), position(y, target.height)])
                for y in axis for x in axis]

    grid = samples(range(5, side, 11))
    errors = [error_at(x, grid) for x in range(wide.width - side + 1)]
    best = errors.index(min(errors))
    if errors.count(errors[best]) != 1:
        raise ValueError("Multiple equally good positions")
    dense = error_at(best, samples(range(side)))
    return (best, f"{dense:.3f}", f"{errors[best]:.3f}",
            f"{sorted(errors)[1]:.3f}", f"{statistics.median(errors):.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory containing cited originals")
    args = parser.parse_args()
    wide = Image.open(BytesIO(photo(args.folder, "yjc.jpg")))
    records = [
        ("383784.jpg", None, None),
        ("legal-fa.pdf", 30, "/Image210"),
        ("legal-en.pdf", 30, "/Image219"),
        ("legal-lahore.pdf", 30, "/Image210"),
        ("bkk_legal.pdf", 30, "/Image219"),
        ("S_2026_363.pdf", 32, "/Image130"),
        ("S_2026_363.docx", None, "word/media/image23.jpeg"),
        ("helsinki.pdf", 26, "/Im1"),
        ("helsinki.pdf", 109, "/Im0"),
    ]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["file", "pdf_page", "member", "image_sha256", "width", "height",
                  "best_x", "dense_mean_error", "grid_best_error", "grid_second_error", "grid_median_error"])
    for name, page, key in records:
        if name != "S_2026_363.pdf" and not resolve_source(args.folder, name).is_file():
            continue
        raw = photo(args.folder, name, page, key)
        image = Image.open(BytesIO(raw))
        out.writerow([name, page, key, sha256(raw).hexdigest(), *image.size, *locate(wide, image)])


if __name__ == "__main__":
    main()
