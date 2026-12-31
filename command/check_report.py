"""Check names in the English version of A/80/717–S/2026/363 with Poppler."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess


def pages_of(report):
    digest = hashlib.sha256(report.read_bytes()).hexdigest()
    if digest != "6a0ab8e03b3e93d9140ea40e8b37da9dbb9048a3ab31be37f32b4d72e39c3cb8":
        raise SystemExit("This file differs from the English PDF examined.")
    output = subprocess.check_output([
        "pdftotext", "-layout", "-enc", "UTF-8", str(report.resolve()), "-"
    ]).decode("utf-8")
    pages = [" ".join(x.split()) for x in output.rstrip().split("\f")]
    if len(pages) != 47 or any(not page for page in pages):
        raise SystemExit("Expected 47 nonempty pages.")
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    pages = pages_of(args.pdf)
    print(f"{len(pages)} pages")
    terms = {
        "Guard or Guards": r"\bguards?\b",
        "IRGC": r"\bi\.?\s*r\.?\s*g\.?\s*c\b",
        "Pasdaran": r"\bpasdaran\b",
        "Sepah": r"\bsepah\b",
        "Basij": r"\bbasij\w*\b",
        "police": r"\bpolice\b",
    }
    for label, term in terms.items():
        matches = [(i, page[max(0, m.start()-28):m.end()+28])
                   for i, page in enumerate(pages, 1)
                   for m in re.finditer(term, page, re.I)]
        print(label, len(matches), "occurrences", sorted({i for i, _ in matches}))
        if label != "police":
            for i, fragment in matches:
                print(" ", i, fragment)
        if label == "Basij" and [i for i, _ in matches] != [1, 7, 14]:
            raise SystemExit("Basij page check failed.")
        if label == "police" and not any(i == 12 for i, _ in matches):
            raise SystemExit("Police reference missing on page 12.")
        if label not in ("police", "Basij") and matches:
            raise SystemExit("Unexpected match.")
    anchors = ["minimum use of force", "maximum restraint"]
    if not all(a in pages[11].lower() for a in anchors):
        raise SystemExit("Page 12 anchors missing.")


if __name__ == "__main__":
    main()
