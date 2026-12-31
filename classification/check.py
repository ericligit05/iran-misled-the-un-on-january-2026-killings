"""Check selected text and figures in the national and provincial comparison."""
import argparse
import csv
import datetime
import hashlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك", "01234567890123456789یک")


def norm(text):
    text = text.translate(DIGITS)
    text = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", " ", text)
    return " ".join(text.split())


def numbers(text):
    return [int(n) for n in re.findall(r"[0-9]+", re.sub(r"(?<=\d)[,٬](?=\d)", "", norm(text)))]


class Body(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip = max(self.skip - 1, 0)

    def handle_data(self, text):
        if not self.skip:
            self.words.append(text)


def extract(path, page):
    if path.suffix == ".html":
        parser = Body()
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        return norm(" ".join(parser.words))
    if path.suffix == ".pdf":
        return norm(subprocess.check_output(
            ["pdftotext", "-f", page, "-l", page, "-layout", str(path), "-"],
            encoding="utf-8"))
    if path.suffix == ".docx":
        with zipfile.ZipFile(path) as doc:
            xml = ET.fromstring(doc.read("word/document.xml"))
        return norm(" ".join("".join(p.itertext()) for p in xml.findall(".//{*}p")))
    raise ValueError(f"Unsupported source type {path.suffix}")


def check(table, originals):
    with table.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 93 or len(set(r["file"] for r in rows)) != 53:
        raise ValueError("Expected 93 passages from 53 captures")
    metadata = {}
    parsed = {}
    hashes = {}
    found = {}
    for row in rows:
        key, fn = row["key"], row["file"]
        if not key or key in found or Path(fn).name != fn or not norm(row["passage"]):
            raise ValueError(f"Invalid record {key}")
        datetime.date.fromisoformat(row["date"])
        info = (row["url"], row["sha256"], row["captured_utc"])
        if not (info[0].startswith("https://") or (fn == "mehr21.html" and info[0] == "Mehr 6727693")) or not re.fullmatch(r"[a-f0-9]{64}", info[1]):
            raise ValueError(f"{key} invalid URL or digest")
        if info != metadata.setdefault(fn, info):
            raise ValueError(f"Different metadata for {fn}")
        if originals:
            path = originals / fn
            if fn not in hashes:
                hashes[fn] = hashlib.sha256(path.read_bytes()).hexdigest()
            if hashes[fn] != row["sha256"]:
                raise ValueError(f"{key} wrong SHA-256 for {fn}")
            index = fn, row["page"]
            if index not in parsed:
                parsed[index] = extract(path, row["page"])
            if norm(row["passage"]) not in parsed[index]:
                raise ValueError(f"{key} passage missing in {fn}")
        found[key] = numbers(row["passage"])
    expected = {
        "geneva": [3117, 2427], "meeting": [3117, 2427],
        "letter1": [2427, 3117], "report6": [2427, 3117],
        "report22": [2427, 3117], "national": [2427, 3117], "foundation": [2427, 3117],
        "minister": [3117, 2427, 690], "spokeswoman": [2700], "abc": [2500],
        "z_total": [12], "z_local": [12, 9, 2], "z_foundation": [12], "z_arrests": [85],
        "alborz1": [260], "alborz2": [332], "alborz3": [167, 35], "alborz4": [70],
        "alborz5": [123], "raz_early": [400, 80], "raz_unknown": [15], "raz_final": [17],
        "raz_toll": [340, 377], "raz_filed": [298, 250], "raz_visits": [200],
        "raz_june": [302, 226], "raz_dec": [250], "raz_split": [180, 70],
        "raz_larger": [19, 13, 12, 5, 5], "raz_smaller": [2],
        "raz_question": [18, 19], "raz_ordinary": [250, 236], "raz_forces": [14, 10, 2, 2],
        "raz_approval": [14, 236], "raz_registered": [236],
        "raz_counties": [19, 13, 1, 12, 3, 5, 1, 2, 1, 1, 1, 1, 1, 5, 2, 2],
        "raz_districts": [250, 180, 70, 28, 96, 83],
        "raz_end": [400], "admission": [2427, 1521], "pending": [150, 200, 700],
        "visit_plan": [1671]
    }
    for key, values in expected.items():
        if found.get(key) != values:
            raise ValueError(f"{key} expected {values}, got {found.get(key)}")
    # The Persian passage writes Tarom's one as a word. Check it before conversion.
    snippets = {row["key"]: norm(row["passage"]) for row in rows}
    # Preserve qualifications that affect which units and stages can be compared.
    required = {
        "geneva": ("direct result of terrorist operations",),
        "leader": ("No matter where the bullet came from",),
        "z_foundation": ("در حکم شهید",),
        "z_instructions": ("دستورالعمل‌های ابلاغی",),
        "z_attribution": ("گروه‌های معاند و تروریستی",),
        "kur_pair": ("دو نفر از شهروندان",),
        "kur_status": ("شهید محسوب شده‌اند", "شناسایی و دستگیری", "ادامه دارد"),
        "kur_blame": ("عناصر نفوذی",),
        "alborz3": ("پرونده ۱۶۷ خانواده", "حدود ۳۵ خانواده", "اعلام آمادگی"),
        "alborz4": ("در ابتدای روند پیگیری حدود",),
        "alborz_action": ("تشکیل پرونده را نپذیرفته‌اند",),
        "raz_early": ("کمتر از ۴۰۰", "بیش از ۸۰"),
        "raz_final": ("احراز شهادت", "نهایی شده"),
        "raz_pending": ("در حال انجام",),
        "raz_filed": ("۲۵۰ پرونده", "وارد فرایند رسمی شده"),
        "raz_june": ("۲۲۶ مورد تأیید شده",),
        "raz_dec": ("امکان دیدار با ۲۵۰ خانواده",),
        "raz_ordinary": ("مردم عادی", "مسئولیت یا جایگاه نظامی نداشتند"),
        "raz_approval": ("شورای تأمین شهرستان و استان", "شهادت ۲۳۶ نفر را تأیید کرده"),
        "raz_registered": ("همچنان ادامه داشته باشد", "در سامانه‌های بنیاد به‌عنوان شهید ثبت شده‌اند"),
        "raz_counties": ("جغتای 3 نفر", "صالح آباد، 1 نفر"),
        "services": ("رسمی پذیرش شده‌اند", "تمامی خدمات"),
        "pending": ("حدود ۱۵۰ تا ۲۰۰ پرونده", "حدود ۷۰۰ پرونده", "جذب خانواده‌ها"),
        "visit_plan": ("احراز شده", "ثبت شده‌اند"),
        "count": ("تا جایی که اطلاع دارم",),
    }
    for key, phrases in required.items():
        if not all(norm(s) in snippets[key] for s in phrases):
            raise ValueError(f"{key} missing qualifier")
    if "یک شهید به شهرستان طارم" not in snippets["z_local"]:
        raise ValueError("Missing Tarom count")
    if not all(s in snippets["z_areas"] for s in
               ("9 نفر", "دو نفر در شهرستان ابهر", "یک نفر در شهرستان طارم")):
        raise ValueError("Zanjan distribution changed")
    if sum(found["z_local"][1:]) + 1 != found["z_foundation"][0]:
        raise ValueError("Zanjan subtotal changed")
    if sum(found["raz_split"]) != found["raz_dec"][0]:
        raise ValueError("Razavi subtotal changed")
    if "هر کدام یک شهید" not in snippets["raz_single"]:
        raise ValueError("Missing single-death rate")
    # The local republication separates the last two county groups with punctuation.
    # Use the hand counts for the extract-only run and re-count from the full text when present.
    groups = [3, 6]
    if originals:
        match = re.search(
            r"قوچان 5 شهید، شهرستانهای (.*?) هر کدام 2 شهید و شهرستان های (.*?) هر کدام یک شهید",
            parsed[("asr.html", "")],
        )
        if not match:
            raise ValueError("December county enumeration missing")
        groups = [len(re.split("،| و ", part)) for part in match.groups()]
        if groups != [3, 6]:
            raise ValueError("December county grouping changed")
    listed = sum(found["raz_larger"]) + groups[0] * found["raz_smaller"][0] + groups[1]
    mashhad, remainder = found["raz_split"]
    total_dec, ordinary = found["raz_ordinary"]
    forces, *groups = found["raz_forces"]
    if sum(groups) != forces or ordinary + forces != total_dec:
        raise ValueError("December civilian and armed forces figures changed")
    if found["raz_approval"] != [forces, ordinary] or found["raz_registered"] != [ordinary]:
        raise ValueError("Approval and registration figures changed")
    total_dec2, mashhad2, remainder2, *districts = found["raz_districts"]
    outside = sum(found["raz_counties"])
    if (total_dec2, mashhad2, remainder2) != (total_dec, mashhad, remainder) or outside != remainder:
        raise ValueError("December county comparison changed")
    if outside - listed != found["raz_counties"][4] + found["raz_counties"][10]:
        raise ValueError("Difference between county lists changed")
    print(f"{len(rows)} passages in {len(set(r['file'] for r in rows))} files")
    print("Matched originals" if originals else "Extracts only, originals unchecked")
    total, classified = found["geneva"]
    labelled, filed = found["raz_filed"]
    base, admitted = found["admission"]
    print(f"Geneva {total} - {classified} = {total - classified}")
    print("Zanjan 9 + 2 + 1 = 12")
    print(f"Razavi Khorasan, February {labelled} - {filed} = {labelled - filed}")
    print("Razavi Khorasan, December 180 + 70 = 250")
    print(f"21 December counties {mashhad} + {listed} = {mashhad + listed}, difference {remainder - listed}")
    print(f"22 December counties {mashhad2} + {outside} = {mashhad2 + outside}")
    print(f"Mashhad districts add to {sum(districts)}, Mashhad total {mashhad2}")
    print(f"22 December registered civilians {ordinary}, forces {forces}, total {total_dec}")
    print(f"Foundation services, November {admitted} / {base} = {100 * admitted / base:.1f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=HERE / "passages.csv")
    parser.add_argument("--sources", type=Path)
    args = parser.parse_args()
    try:
        check(args.table, args.sources)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
