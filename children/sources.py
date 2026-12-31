"""Read the supporting editions. Return only the fields used in the comparison."""

from compare import require, norm, key, pages
import csv
import html
import re


def compact(text):
    return " ".join(norm(text).split())


def text_nodes(path):
    text = re.sub(
        r"(?is)<(script|style)\b.*?</\1>", " ", path.read_text(encoding="utf8")
    )
    return norm(html.unescape(re.sub(r"<[^>]+>", "|", text)))


def september(pdf):
    """Preserve the two IHR annexes separately. Printed numbering restarts."""
    document = pages(pdf)
    rows = []
    for annex, first, last, count in [(1, 69, 161, 3895), (2, 163, 170, 324)]:
        n = 0
        for pg in range(first, last + 1):
            for line in document[pg - 1].splitlines():
                cells = re.split(r" {2,}", norm(line).strip())
                if len(cells) < 5 or not cells[-1].isdigit():
                    continue
                if len(cells) == 6 and cells[2] == "37" and "(" in cells[3]:
                    cells[3:5] = [" ".join(cells[3:5])]
                place, age, name, number = cells[-4:]
                n += 1
                require(int(number) == n, "September list row sequence")
                rows.append(
                    dict(
                        src="IHR-S" + str(annex),
                        no=n,
                        page=pg,
                        name=name,
                        age=age,
                        date=" ".join(cells[:-4]),
                        place=place,
                    )
                )
        require(n == count, "September annex length")
    return rows


def hrana(pdf):
    doc = pages(pdf)
    children = []
    for pg in range(177, 217):
        for block in re.split(r"\n\s*\n", norm(doc[pg - 1]).strip()):
            text = compact(block)
            if "شهر محل" not in text:
                continue
            parts = [v.strip() for v in text.split("–")]
            require(len(parts) == 7, "Unexpected child record")
            _, raw, city, province, date, source, status = parts
            # On PDF page 213 the first name and number wrap into the province column.
            if pg == 213 and parts[0]:
                end, city, heading, tail = parts[:4]
                raw, rest = tail.split(maxsplit=1)
                raw += " " + end
                province = heading + rest
            m = re.match(r"^(\d+)\s*(.+)", raw)
            require(m and int(m[1]) == len(children) + 1, "HRANA list row sequence")
            value = lambda f: f.split(":", 1)[-1].strip()
            children.append(
                dict(
                    src="HRA-C",
                    no=int(m[1]),
                    page=pg,
                    name=m[2],
                    place=value(province),
                    city=value(city),
                    date=date,
                    first_source=value(source),
                    status=value(status),
                    age="کودک",
                )
            )
    require(len(children) == 236, "HRANA child records")
    require(sum(x["status"] == "تایید شد" for x in children) == 230, "HRANA status")
    general = []
    for pg in range(217, 669):
        text = norm(doc[pg - 1]).replace("−", "–")
        for m in re.finditer(
            r"(?m)^\s*(\(?)[ ]*–\s*(\d{1,4})\s*([^–\n]+?)\s*–\s*شهر محل", text
        ):
            tail = compact(text[m.end() : m.end() + 250]).split("–")
            city = tail[0].split(":")[-1].strip()
            prov = tail[1].split(":")[-1].strip() if len(tail) > 1 else ""
            general.append(
                dict(
                    src="HRA-G",
                    no=int(m[2]),
                    page=pg,
                    name=m[1] + m[3],
                    age="?",
                    place=prov,
                    city=city,
                )
            )
        # A single wrapped entry like no. 221 in the children's section.
        if pg == 256:
            m = re.search(r"(?m)^\s*(\S+)\s*–\s*شهر محل[^\n]*\n\s*–\s*390(\S+)", text)
            require(m, "Wrapped general entry")
            general.append(
                dict(
                    src="HRA-G",
                    no=390,
                    page=pg,
                    name=m[2] + " " + m[1],
                    age="?",
                    place="",
                    city="",
                )
            )
    require(len(general) == 4162, "HRANA general records")
    return children, general


def victims(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        for n, rec in enumerate(csv.DictReader(file), 2):
            d = rec["Date of Death"].strip()
            if d and not ("2025-12-28" <= d[:10] <= "2026-02-28"):
                continue
            if rec["Status"] != "killed" or not key(rec["Persian Name"]):
                continue
            yield dict(
                src="IV",
                no=n,
                name=rec["Persian Name"],
                age=rec["Age"].strip() or "?",
                place=rec["Location of Death"],
                date=d,
            )


def bbc(path):
    content = path.read_text(encoding="utf-8")
    cards = {}
    for n, field, value in re.findall(
        r'"card_(\d+)_(firstname|secondname|job|modal_box1)":"([^"]*)"', content
    ):
        cards.setdefault(n, {})[field] = value
    require(len(cards) == 310, "BBC card count")
    for n, fields in cards.items():
        age = re.search(r"(\d+)\s*سال", norm(fields.get("job", "")))
        yield dict(
            src="BBC",
            no=int(n),
            name=fields["firstname"] + " " + fields["secondname"],
            age=age[1] if age else "?",
            place=fields.get("modal_box1", ""),
        )


def teachers(path):
    # Entries explicitly giving an age in years only. Two entries share a single marker.
    text = re.sub(r"\s*\|+\s*", " ", text_nodes(path))
    for i, entry in enumerate(text.split("🥀")[1:], 1):
        for part in re.split(r"(?=\b20[1]\.\s|\b251\.\s)", entry):
            m = re.match(r"^\s*(\d{1,3})\s*\.\s*(.+)", part, re.S)
            if m:
                n, s = int(m[1]), m[2]
            elif i == 178:
                n, s = 178, part.strip()
            else:
                continue
            ag = re.findall(r"(\d+)\s*ساله", s)
            if len(ag) != 1:
                continue
            name = re.split(r"[_/()،\d–-]", s)[0].strip()
            if len(name.split()) >= 2:
                yield dict(src="T", no=n, name=name, age=ag[0], place="")


def intl(path):
    text = re.sub(r"[\s|]*\|[\s|]*", " | ", text_nodes(path))
    for n, m in enumerate(
        re.finditer(r"\| ([^|]{3,60}) \| (\d{1,3}) \| ساله \| ([^|]*)", text), 1
    ):
        yield dict(src="INT", no=n, name=m[1], age=m[2], place=m[3].strip())


def read(directory):
    h, g = hrana(directory / "hrana_fa.pdf")
    return (
        september(directory / "ifa.pdf")
        + h
        + g
        + list(victims(directory / "victims.csv"))
        + list(bbc(directory / "bbc.html"))
        + list(teachers(directory / "roshangari.html"))
        + list(intl(directory / "javidnaman.html"))
    )


def minor(age):
    return age in ("کودک", "4.5ماهه") or (age.isdigit() and 0 < int(age) < 18)


def adult(age):
    return age == "اواخر دهه 20" or (age.isdigit() and int(age) >= 18)
