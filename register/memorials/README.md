# The Martyrs Foundation confirmed five names. The revision dropped one of them.

On 12 January 2026, the Martyrs Foundation director responsible for the counties of Tehran province reported that martyr status had been confirmed for five people. The Foundation quotes him using the words «احراز شهادت […] تائید شده است», meaning that recognition of martyr status had been confirmed. The 1 February presidential spreadsheet lists one of those names twice under the same six-digit ID ending. **The 3 February revision drops both rows.** No revised row has that surname or the same ending. In the first file, one copy had separate name and father fields. The other put the full name in the surname field. Why did the revision drop both?

In Qazvin, the provincial Foundation later reported that its director had visited ten families. One of those names appears once in the first spreadsheet and disappears in the same revision. The two cases belong to **different groups of repeated ID endings**.

The Qazvin report gives investigators a way to check the change. Four other names in its December account also appear on the office’s January funeral list. All four survive in both national files. Two rights reports also list the disappearing name in Qazvin. The Foundation's reporting supplies a reason to request its underlying file. Neither provincial notice prints a father’s name or ID for these entries. A namesake or a correction remains possible.

**Request the five recognition decisions, the Qazvin visit records and any referrals to the national compiler.** Compare those records under protection with the entries before and after revision and any later corrections. A visit shows how the Foundation described the family. Its decision would establish formal recognition.

## What changed in the other direction

Five names in reports dated before the first national publication match entries in the group of 97 newly appearing endings, with no exact name match in the first file. Three of the five come from a police announcement, one from an Isfahan Foundation report and one from an Alborz funeral report. Two further exact matches occur in December reports from Fars and Alborz. All seven strings match the revised names character for character when the two national fields are joined by a space. A different name in the group also appears twice in the first national file. We exclude that collision from the seven.

The January notices show that some names were public well before the revision. The notices do not show when the registry verified the ID digits. They provide no independent check of the 97 endings themselves.

## Eight names in Gilan

On 11 January the provincial director of the Martyrs Foundation named eight people. Iran’s state broadcaster, IRIB, printed the same eight names the next day in a different order. **Three names are absent from the first national list. Each appears once in the revision, among the 97 new ID endings.** Two match letter for letter. The third differs by one space. These three are distinct from the seven above.

Four other names match both editions under the spelling rules below. The eighth begins a longer name in both. We counted the name repeated for a separate funeral only once and kept this comparison separate from the 18 groups below.

Check the first paragraphs of IRIB reports 5684885 (11 January, 17:02) and 5685203 (12 January, 09:59). Defence Press attributed nine names to the director on 11 January (805700). Seven agree with IRIB, including two of the three. Its Gilan paragraph on 12 January (805764) includes all three. The reports give no ID numbers. When did the province send each name to the national office, and what response did it receive from the civil registry?

[Repeat the Gilan comparison](gilan.py) with the two protected IRIB captures saved as `5684885.html` and `5685203.html`, and the original workbooks. Run `python3 -B gilan.py /path/to/notices /path/to/originals/national` from this directory. The script checks the four files against their digests, extracts both passages before consulting either workbook and reports counts only.

## Full comparison

The unit is a printed mention in a selected group. Some sources name the same people. The sources cover different events and heavily feature security personnel. The 119 mentions contain 111 distinct normalized strings. No population rate follows from this selection.

| Source groups in 2026 | Mentions | In both | First only | Revision only | Neither |
|---|---:|---:|---:|---:|---:|
| Nine provincial notices, 11–31 January | 56 | 45 | 1 | 2 | 8 |
| Police announcement, 21 January | 28 | 16 | 0 | 3 | 9 |
| Eight provincial visit reports, 19–29 December | 35 | 23 | 1 | 2 | 9 |
| **All 18 groups** | **119** | **84** | **2** | **7** | **26** |

**A short name can be misleading.** Four of six printed names in one December Isfahan report appear at the start of longer names in both national files. Across all groups, 14 of the 26 names without an exact match start a longer name in the revision. Eleven do so in the first file. Treat all 26 as unresolved by this comparison. Even an exact match can point to different people.

All ten names on the January Qazvin roll and all seven names on the North Khorasan roll appear in both files. On 11 January the Razavi Khorasan director also reported that martyr status had been confirmed for eight people. Six match both files exactly. The remaining two have plausible spelling or length variants in both. These are useful checks on a claim of systematic omission.

## Reproduction

[Aggregate results](controls.json) give separate counts for each notice. [The comparison program](check.py) reads the captured reports and both spreadsheets. It selects the enumerated passages before testing national names. Full text, source URLs that identify individuals, document hashes and the row-level comparisons are held separately for protected review. The public files alone let readers test the matching rules. They cannot authenticate the inputs.

Use Python 3.12 with the [pinned packages](requirements.txt). From this directory, run the following commands in a private environment.

```sh
python3 -m pip install -r requirements.txt
python3 -B test_check.py
python3 -B check.py /path/to/protected-inputs --check controls.json
```

The first test uses invented strings. The last command verifies source digests, rebuilds the comparison and fails if any aggregate differs. It prints counts only. The optional private output mode writes identifying information and belongs only in protected storage.

The program uses Unicode compatibility normalization, aligns common Arabic and Persian letter forms and keeps letters alone. It joins the given name and surname in worksheet order. An exact normalized string in each file counts once per mention even when it appears in several rows. The nonunique count flags those multiple possibilities. The program tests each complete list against both national files, all 97 rows with new endings and all 25 rows whose endings disappear. Nearest spellings and shorter forms remain separate from exact results.

| Group codes | Scope |
|---|---|
| QJ, QD | Qazvin funeral and later family visits |
| TC, TM | Tehran counties funeral and Tehran family visits |
| KN, KR, KF, MA, AJ | North Khorasan, Razavi Khorasan, Fars, Mazandaran and Alborz notices |
| IS, PA | Isfahan family visits and national police announcement |
| AD, FD, GD, EA, ID, RA, RB | December visits in Alborz, Fars, Golestan, East Azerbaijan, Isfahan and two in Rey |

The count excludes individual reports found by looking for a specific national name. The selection of documents itself was informed by searches for such names. The sources give publication dates. A later retrieval cannot establish the exact text displayed on an earlier day.
