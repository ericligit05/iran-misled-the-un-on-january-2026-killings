"""Compare news photographs with JPEG images in the two editions and the report to the UN."""
import argparse
import csv
import hashlib
from pathlib import Path
import sys

import cv2
import numpy as np
from pypdf import PdfReader
from pypdf.generic import ContentStream


def jpeg(b):
    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise ValueError("JPEG image could not be decoded")
    return im


def images(pdf):
    doc = PdfReader(pdf)
    # Count direct JPEG placements once per object per page.
    for page_no, page in enumerate(doc.pages, 1):
        resources = page["/Resources"].get("/XObject")
        if resources is None or page.get_contents() is None:
            continue
        objects = resources.get_object()
        parts = {}
        seen = set()
        # A negative determinant reverses orientation. Restore the displayed
        # handedness before matching. SIFT handles rotation.
        reflected = False
        stack = []
        for operands, op in ContentStream(page.get_contents(), doc).operations:
            if op == b"q":
                stack.append(reflected)
            elif op == b"Q":
                reflected = stack.pop()
            elif op == b"cm":
                a, b, c, d = map(float, operands[:4])
                reflected ^= a * d < b * c
            if op != b"Do":
                continue
            ref = objects.raw_get(operands[0])
            obj = ref.get_object()
            if obj["/Subtype"] != "/Image" or "/DCTDecode" not in str(obj.get("/Filter")):
                continue
            number = ref.idnum
            if number in seen:
                continue
            seen.add(number)
            im = jpeg(obj.get_data())
            if reflected:
                im = cv2.flip(im, 0)
            # The book places this image as three adjacent horizontal strips.
            if pdf.name == "book_london.pdf" and page_no == 17 and number in (81, 82, 83):
                if reflected:
                    raise ValueError("Check the page 17 strip orientation")
                parts[number] = im
                continue
            yield page_no, str(number), int(reflected), im
        if parts:
            if set(parts) != {81, 82, 83}:
                raise ValueError("Check the street photograph on page 17")
            yield page_no, "81+82+83", 0, np.vstack([parts[i] for i in (81, 82, 83)])


def features(im):
    kp, desc = cv2.SIFT_create().detectAndCompute(im, None)
    return np.array([k.pt for k in kp], dtype=np.float32), desc


def score(src, dst):
    xy, a = src
    uv, b = dst
    if a is None or b is None or min(len(a), len(b)) < 4:
        return 0
    # Each keypoint in the PDF can vote once. Keep the closest vote per source point.
    pairs = cv2.BFMatcher(cv2.NORM_L2).knnMatch(b, a, k=2)
    used, points = set(), []
    for best, other in sorted(pairs, key=lambda pair: pair[0].distance):
        if best.distance < .75 * other.distance and best.trainIdx not in used:
            used.add(best.trainIdx)
            points.append((best.queryIdx, best.trainIdx))
    if len(points) < 4:
        return 0
    i, j = np.array(points).T
    transform, ok = cv2.estimateAffine2D(
        xy[j], uv[i], method=cv2.RANSAC, ransacReprojThreshold=3.0
    )
    return 0 if transform is None else int(ok.sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder containing the files listed in sources.csv")
    args = parser.parse_args()
    cv2.setNumThreads(1)
    cv2.setRNGSeed(0)
    paths = {}
    with Path(__file__).with_name("sources.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            p = args.folder / row["filename"]
            if row["sha256"] != hashlib.sha256(p.read_bytes()).hexdigest():
                raise ValueError(f"File differs from the source copy: {p.name}")
            paths[p.name] = p
    refs = {name: features(jpeg(p.read_bytes())) for name, p in paths.items() if p.suffix == ".jpg"}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["document", "PDF page", "image objects", "reflected", *refs])
    for name in ("book_london.pdf", "book_helsinki.pdf", "S_2026_363.pdf"):
        for page, ids, reflected, im in images(paths[name]):
            dst = features(im)
            out.writerow([name, page, ids, reflected, *(score(src, dst) for src in refs.values())])


if __name__ == "__main__":
    main()
