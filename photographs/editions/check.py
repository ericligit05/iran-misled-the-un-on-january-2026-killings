"""Verify preserved files offline. Requires pypdf and Pillow."""
import argparse
import csv
import hashlib
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageStat
from pypdf import PdfReader


HERE = Path(__file__).resolve().parent
ALT = "تخریب اموال عمومی توسط اغتشاشگران - مبارکه اصفهان"
EARLY = ("Inside view of the Grand Mosque in Sarableh",
         "Al-Rasoul Mosque in Tehran, set ablaze by terrorists")
LATE = ("Interior view of the Grand Mosque in Sarableh",
        "Al-Rasoul Mosque in Tehran set ablaze by terrorist elements.")
LABELS = ("hall", "exterior", "interior")
DIMS = ((813, 1080), (800, 557), (266, 185))


def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def load(root, register):
    files = {}
    urls = {}
    with (HERE / register).open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src, delimiter="\t"):
            key = row["key"]
            path = root / row["filename"]
            require(key not in files and path.stat().st_size == int(row["bytes"])
                    and digest(path.read_bytes()) == row["sha256"], key + " file mismatch")
            files[key], urls[key] = path, row["url"]
    return files, urls


class Gallery(HTMLParser):
    """Collect each thumbnail and its enclosing link inside div#gallery."""
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.link = None
        self.images = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "div" and (self.depth or d.get("id") == "gallery"):
            self.depth += 1
        if self.depth and tag == "a":
            self.link = d.get("href")
        if self.depth and tag == "img":
            self.images.append((self.link, d.get("alt")))

    def handle_endtag(self, tag):
        if tag == "a":
            self.link = None
        if tag == "div" and self.depth:
            self.depth -= 1


def posts(files, urls):
    for lang, date in (("en", "2026/01/26 - 14:57"), ("fa", "۱۴۰۴/۱۱/۰۶- ۱۵:۰۸")):
        source = files["post_" + lang].read_text(encoding="utf-8")
        post = urlsplit(urls["post_" + lang]).path
        link = urlsplit(urls["rome_" + lang]).path
        require(date in source and 'value="' + post + '"' in source
                and "href='" + link + "'" in source, "Rome notice " + lang)
    gallery = Gallery()
    gallery.feed(files["gallery"].read_text(encoding="utf-8"))
    require(len(gallery.images) == 57 and all(a == ALT for _, a in gallery.images),
            "gallery alternative text")
    for pos, name in [(31, "1404102015361887635308444.jpg"), (55, "1404102015362289535308444.jpg")]:
        require(gallery.images[pos - 1][0].endswith("/" + name), "gallery order")


def text(page):
    return " ".join(page.extract_text().split())


def paintings(page):
    """Resolve direct image draws in page order. Do not descend into forms."""
    stack = []
    for args, op in page.get_contents().operations:
        if op == b"BDC":
            stack.append(args[1].get("/MCID") if isinstance(args[1], dict) else None)
        elif op == b"BMC":
            stack.append(None)
        elif op == b"EMC":
            stack.pop()
        elif op == b"Do":
            ref = page["/Resources"]["/XObject"].raw_get(args[0])
            obj = ref.get_object()
            if obj["/Subtype"] == "/Image":
                ids = [i for i in stack if i is not None]
                yield ref, ids[-1] if ids else None
    require(not stack, "unbalanced marked content")


def parents(doc):
    nums = doc.root_object["/StructTreeRoot"]["/ParentTree"]["/Nums"]
    return dict(zip(nums[::2], nums[1::2]))


def descriptions(doc):
    """Keep other descriptions private. Compare strings without printing them."""
    tree = parents(doc)
    labels = []
    for p in doc.pages:
        if "/StructParents" not in p:
            continue
        for ref in tree[p["/StructParents"]].get_object():
            obj = ref.get_object()
            if hasattr(obj, "get") and obj.get("/S") == "/Figure" and obj.get("/Alt"):
                labels.append(str(obj["/Alt"]))
    return labels


def check_stream(doc, path, fid):
    """Locate the exact figure dictionary in the compressed object stream."""
    num, index = doc.xref_objStm[fid]
    obj = doc.get_object(num)
    raw, start = obj.get_data(), obj["/First"]
    offsets = list(map(int, raw[:start].split()))
    ids = list(zip(offsets[::2], offsets[1::2]))
    require(len(ids) == obj["/N"] and ids[index][0] == fid, "object index")
    start_at = start + ids[index][1]
    stop_at = start + ids[index + 1][1] if index + 1 < len(ids) else len(raw)
    body = raw[start_at:stop_at]
    label = b"\xfe\xff" + ALT.encode("utf-16-be")
    for c in (b"\\", b"(", b")"):
        label = label.replace(c, b"\\" + c)
    require(b"/Alt(" + label + b")" in body, "raw figure description")
    require(doc.xref[0][num] < path.read_bytes().index(b"%%EOF"), "stream offset")


def rgb(data):
    return Image.open(BytesIO(data)).convert("RGB")


def compare(a, b):
    left, right = rgb(a), rgb(b)
    require(left.size == right.size, "unequal image dimensions")
    value = sum(ImageStat.Stat(ImageChops.difference(left, right)).mean) / 3
    require(value < 3, "unexpected pixel difference")
    return format(value, ".4f")


def inspect(key, path, doc, pages, caption, rows, tagged=True, raw_check=False):
    tree = parents(doc) if tagged else {}
    data = []
    for i, (n, which) in enumerate(zip(pages, [(0,), (1, 2)])):
        p = doc.pages[n - 1]
        require(caption[i] in text(p), key + " caption on page " + str(n))
        draws = list(paintings(p))
        require(len(draws) == len(which) + int(key == "bern" and i == 0), "image count")
        for (image, mid), pos in zip(draws, which):
            o = image.get_object()
            require((o["/Width"], o["/Height"]) == DIMS[pos] and mid is not None, "image size or tag")
            data.append(o._data)
            fnum, label = "-", "-"
            if tagged:
                ref = tree[p["/StructParents"]].get_object()[mid]
                fig = ref.get_object()
                fnum = ref.idnum
                require(fig["/S"] == "/Figure" and fig.raw_get("/Pg").idnum == p.indirect_reference.idnum
                        and fig["/K"] == [mid], "figure does not link back to this page and image")
                require(fig.get("/Alt") == (ALT if pos == 1 else None), "wrong figure description")
                label = "Mobarakeh" if pos == 1 else "absent"
                if raw_check and pos == 1:
                    check_stream(doc, path, fnum)
            rows.append((key, n, LABELS[pos], image.idnum, mid, fnum, label, digest(o._data)))
    return data


def derivative(a, b):
    require(len(a.pages) == len(b.pages) and "/StructTreeRoot" not in b.root_object, "derivative")
    for page, (x, y) in enumerate(zip(a.pages, b.pages), start=1):
        s = x.get_contents().get_data()
        if page == 2:
            s = b"q\n" + s + b"\nQ\nq 1 0 0 1 0 0 cm /FFT0 Do Q\n"
        require(s == y.get_contents().get_data() and x.get("/StructParents") == y.get("/StructParents"),
                "page stream " + str(page))


def collection(key, doc, rows):
    require("/StructTreeRoot" not in doc.root_object, "unexpected structure tree")
    for page, part in [(16, EARLY[0]), (16, EARLY[1]), (112, "Masjid-alrasoul Mosque in Tehran"),
                       (120, "Imam Reza Mosque in Sadra"),
                       (122, "A Mosque in Mobarake"), (123, "Sar Aabele")]:
        require(part in text(doc.pages[page - 1]), key + " printed text")
    require(text(doc.pages[120]) == "123", "uncaptioned page")
    if key == "helsinki":
        for n, ids, labels in [(16, [939, 65, 937], LABELS), (112, [547], ["Tehran facade"]),
                               (121, [939], ["hall"]),
                               (122, [606, 937], ["exterior", "interior"])]:
            draws = [ref for ref, _ in paintings(doc.pages[n - 1])]
            require([r.idnum for r in draws] == ids, "Helsinki object references")
            for ref, label in zip(draws, labels):
                rows.append((key, n, label, ref.idnum, "-", "-", "-", digest(ref.get_object()._data)))


def word(path, rows):
    data = []
    with ZipFile(path) as z:
        rel = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        targets = {r.get("Id"): r.get("Target") for r in rel}
        root = ET.fromstring(z.read("word/document.xml"))
        ps = root.findall(".//{*}p")
        for index, phrase in [(208, LATE[0]), (213, LATE[1])]:
            require(phrase in "".join(t.text or "" for t in ps[index].findall(".//{*}t")), "Word caption")
        for i, index in enumerate((207, 210, 212)):
            drawing, = ps[index].findall(".//{*}drawing")
            pr, = drawing.findall(".//{*}docPr")
            picture, = drawing.findall(".//{*}cNvPr")
            blip, = drawing.findall(".//{*}blip")
            rid, = [v for k, v in blip.attrib.items() if k.endswith("}embed")]
            target = "media/image" + str(11 + i) + ".jpeg"
            require(pr.get("descr") == picture.get("descr") == (ALT if i == 1 else None)
                    and rid == "rId" + str(28 + i) and targets[rid] == target, "Word image binding")
            data.append(z.read("word/" + target))
            rows.append(("word", "-", LABELS[i], rid, "-", "-", "Mobarakeh" if i == 1 else "absent",
                         digest(data[-1])))
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("photographs", type=Path, help="directory containing the photographs supplement")
    ap.add_argument("--languages", type=Path, help="optional directory containing the five additional UN PDFs")
    args = ap.parse_args()
    files, urls = load(args.photographs, "sources.tsv")
    posts(files, urls)
    for key in ("main_record", "no_correction", "positive_control"):
        ids = [e.text for e in ET.parse(files[key]).findall("./{*}record/{*}controlfield")
               if e.get("tag") == "001"]
        require(ids == {"main_record": ["4110961"], "no_correction": [],
                        "positive_control": ["1298268"]}[key], "catalogue results")
    docs = {k: PdfReader(v) for k, v in files.items() if v.suffix == ".pdf"}
    for key, date in [("rome_fa", "D:20260125175108+03'30'"),
                      ("rome_en", "D:20260126094558+03'30'"),
                      ("bern", "D:20260119083750+01'00'")]:
        require(docs[key].metadata.get("/CreationDate") == date, key + " creation date")
    result, rows = {}, []
    fa = ("داخل مسجد سرابله", "مسجدالرسول در تهران")
    booklet = ("Imam Reza Mosque in Sadra", "A Mosque in Mobarake")
    for key, pages, captions in [
        ("bern", (9, 11), booklet), ("rome_fa", (15, 16), fa), ("rome_en", (15, 16), EARLY),
        ("lahore", (15, 16), fa), ("bangkok", (15, 16), EARLY), ("un", (17, 18), LATE)
    ]:
        result[key] = inspect(key, files[key], docs[key], pages, captions, rows,
                              tagged=key not in ("lahore", "bangkok"), raw_check=True)
    require("Sar Aabele" in text(docs["bern"].pages[9]) and "Tehran" in text(docs["bern"].pages[11]),
            "booklet headings")
    for key in ("london", "helsinki"):
        collection(key, docs[key], rows)
    for a, b in [("rome_fa", "lahore"), ("rome_en", "bangkok")]:
        derivative(docs[a], docs[b])
        require(result[a] == result[b] == result["rome_en"], "January image streams")
    first, second, third = (descriptions(docs[k]) for k in ("rome_fa", "rome_en", "un"))
    require(len(first) == 7 and len(second) == 8 and first == second[:7] and second == third,
            "figure description sequence")
    result["word"] = word(files["word"], rows)
    if args.languages:
        others, _ = load(args.languages, "languages.tsv")
        for key, path in sorted(others.items()):
            d = PdfReader(path)
            data = inspect(key, path, d, (17, 18), LATE, rows)
            require(data == result["un"], "additional UN edition images")
    print("edition", "pdf_page", "view", "image_or_rel", "mcid", "figure", "alt", "sha256", sep="\t")
    for name, optional in [("images.tsv", False), ("language-images.tsv", True)]:
        if optional and not args.languages:
            continue
        actual = [[str(v) for v in r] for r in rows if (r[0] not in files) == optional]
        with (HERE / name).open(encoding="utf-8", newline="") as f:
            expected = list(csv.reader(f, delimiter="\t"))[1:]
        require(actual == expected, "reference mismatch in " + name)
    for row in rows:
        print(*row, sep="\t")
    for key in ["rome_en", "bern", "word"]:
        v = [compare(a, b) for a, b in zip(result[key], result["un"])]
        print(f"Mean RGB differences from UN PDF for {key}", *v, sep="\t")


if __name__ == "__main__":
    main()
