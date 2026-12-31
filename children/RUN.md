# Reproduce the comparison

Use Python 3.12 or later. Run commands from this directory. The [offline tests](test_compare.py) use invented tokens. They check duplicate handling, age boundaries, spelling, dates, contradictory records, a deliberately altered source and a deliberately altered result.

```sh
python3 -B -m unittest -v test_compare
python3 -B verify.py
```

Expect 11 passing tests and an arithmetic check of [aggregate.json](aggregate.json). This is a check of the published figures. Regenerating them requires the original files.

## Rebuild with the source editions

Keep the files on a protected local machine. The originals include personal data, so this directory contains neither the lists nor direct download links to them. The [source descriptions](METHOD.md) and the SHA-256 strings in [compare.py](compare.py) and [screen.py](screen.py) specify the editions. All comparisons run offline and return totals.

Install Poppler’s `pdftotext` and [xlrd](requirements.txt). The checked environment used Python 3.12.16, Poppler 26.11.0 and xlrd 2.0.2. Other PDF extraction versions can change spacing and layout. A different file or broken table sequence stops the comparison.

| Local input | Edition |
|---|---|
| `initial.xls` | 1 February workbook via ISNA |
| `office.xls` | 3 February presidential workbook |
| `cfa.pdf` | November IHRNGO report, Persian |
| `ifa.pdf` | September IHRNGO report, Persian, version 2 |
| `hrana_fa.pdf` | HRANA, *The Crimson Winter*, Persian |
| `victims.csv` | Iran Victims table |
| `bbc.html` | BBC Persian cards |
| `roshangari.html` | Teachers’ list reprint |
| `javidnaman.html` | Iran International memorial snapshot |

Replace `INPUTS` with the directory containing the files.

```sh
python3 -m pip install -r requirements.txt
python3 -B compare.py INPUTS
python3 -B screen.py INPUTS
python3 -B verify.py --inputs INPUTS
```

The first comparison needs only the first three files. Expect 157 and 159 one-row matches in successive workbooks, with 156 in common. The screen uses all nine files and [source parsers](sources.py). Expect 82 HRANA matches, 49 agreeing on province and day, 18 adult-age flags across the full 159 and 37 records prioritised for review. The last command runs both comparisons and checks every output against the published totals.

An investigator also has a separate route to inspect the named rows, the earlier comparison and source disagreements. The original records remain subject to their respective publishers’ rights.

[Return to E38](README.md)
