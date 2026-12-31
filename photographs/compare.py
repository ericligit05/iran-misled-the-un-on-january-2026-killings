"""Rebuild image comparisons from the three cited PDFs and the UN Word edition."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageStat
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
LABEL = "تخریب اموال عمومی توسط اغتشاشگران - مبارکه اصفهان"


def checked(directory, name):
    hashes = {row[1]: row[0] for row in
              (s.split() for s in (ROOT / "originals.sha256").read_text().splitlines())}
    raw = (directory / name).read_bytes()
    if sha256(raw).hexdigest() != hashes[name]:
        raise ValueError(f"Unexpected edition of {name}")
    return BytesIO(raw)


def images(source):
    # Index is the PDF page number followed by a one-based image number within the page.
    for number, page in enumerate(PdfReader(source).pages, 1):
        for index, item in enumerate(page.images, 1):
            # For JPEGs decode the original stream once. Generic PDF image
            # extraction can recompress the photograph before comparison.
            obj = item.indirect_reference.get_object() if item.indirect_reference else None
            if obj and obj.get("/Filter") == "/DCTDecode":
                picture = Image.open(BytesIO(obj.get_data()))
                if picture.mode != "RGB" or "/Decode" in obj:
                    raise ValueError("Recheck JPEG colour mapping")
            else:
                picture = item.image
            yield (number, index), picture.convert("RGB")


def difference(left, right):
    """Mean absolute difference per 8-bit RGB channel at native resolution."""
    delta = ImageChops.difference(left, right)
    return sum(ImageStat.Stat(delta).mean) / 3


def word_image(source):
    with ZipFile(source) as archive:
        rels = {e.get("Id"): e.get("Target") for e in
                ET.fromstring(archive.read("word/_rels/document.xml.rels"))}
        xml = ET.fromstring(archive.read("word/document.xml"))
        for drawing in xml.iterfind(".//{*}drawing"):
            prop = drawing.find(".//{*}docPr")
            if prop is None or prop.get("descr") != LABEL:
                continue
            blip = drawing.find(".//{*}blip")
            rel, = [v for k, v in blip.attrib.items() if k.endswith("}embed")]
            target = "word/" + rels[rel]
            if target != "word/media/image12.jpeg":
                raise ValueError("Unexpected image relationship")
            return Image.open(BytesIO(archive.read(target))).convert("RGB")
    raise ValueError("Persian description absent")


def check_pdf_label(source, obj_id, page_index, marker, image_name):
    pdf = PdfReader(source)
    tag = pdf.get_object(obj_id)
    page = pdf.pages[page_index - 1]
    if (tag.get("/S") != "/Figure" or tag.get("/Alt") != LABEL
            or tag.get("/Pg") != page.indirect_reference or list(tag["/K"]) != [marker]):
        raise ValueError("Figure tag does not match the cited page and description")
    stack = []
    draws = []
    for args, op in page.get_contents().operations:
        if op == b"BDC":
            stack.append(args[1].get("/MCID"))
        elif op == b"BMC":
            stack.append(None)
        elif op == b"EMC":
            stack.pop()
        elif op == b"Do" and marker in stack:
            draws.append(args[0])
    if draws != [image_name]:
        raise ValueError("The label does not identify the expected image")


def pairs(directory):
    check_pdf_label(checked(directory, "S_2026_363.pdf"), 413, 18, 4, "/Image90")
    check_pdf_label(checked(directory, "booklet_bern.pdf"), 258, 11, 6, "/Image64")
    letter = dict(images(checked(directory, "S_2026_363.pdf")))
    for item in ["booklet_bern.pdf", "bkk_legal.pdf"]:
        other = dict(images(checked(directory, item)))
        for (page, index), left in letter.items():
            for (other_page, other_index), right in other.items():
                if left.size == right.size:
                    yield [page, index, item, other_page, other_index,
                           *left.size, f"{difference(left, right):.4f}"]
    docx = "S_2026_363.docx"
    top = word_image(checked(directory, docx))
    yield [18, 1, docx, "image12.jpeg", 1, *top.size,
           f"{difference(letter[18, 1], top):.4f}"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path)
    args = parser.parse_args()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["UN_page", "UN_image", "comparison", "page_or_part", "image",
                  "width", "height", "mean_absolute_channel_difference"])
    out.writerows(pairs(args.originals))


if __name__ == "__main__":
    main()
