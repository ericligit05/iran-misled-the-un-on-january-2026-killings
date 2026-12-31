# Checking the evidence

Start with the [national comparison](README.md). The [passage index](passages.csv) gives 93 extracts from 53 text files. The [recording index](recordings.csv) identifies the two recordings quoted from sound, with seek points and file digests. The source publishers retain rights in their material. The indexes omit case files and identifying information about the dead and their families.

## How the records were compared

1. Compare the ambassador’s written text with the UN meeting summary, then read the cover letter and its annex separately. The summary describes the same statement. The letter’s repetition of one total across several pages supplies a single claim.
2. In Persian, distinguish recognition as a martyr, equivalent status, proceedings for a ruling, approval and admission to services. In the Zanjan reports compare the date, issuing bodies and geographical subtotals. In the [other provinces](provinces.md) keep people, files, families and visits separate. A repeated total alone cannot establish that two lists contain the same people.
3. For each attribution, read the sentences before and after the indexed text. Look separately for evidence of the conduct of the person killed, the cause of death, the person who inflicted the injury and any wider operation. A speaker can make claims about all four using different evidence. The [accounts and regulation](accounts.md) give the surrounding context and contrary evidence.

Dates are Gregorian. The index uses publication or source-document dates. The UN letter carries its own date, 27 February, and a later distribution date, 27 April. A broadcast date or posting date need not be the date of the interview. Local times on articles follow the publisher. The UTC capture field records retrieval when known, rounded down to seconds. The Internet Archive dates in links identify the snapshots. English notes explain the selected text, sometimes in summary. The originals control questions about scope and wording.

The Hamoon times in the full programme use the excerpt’s nominal start and are approximate. The Khorasan clip is edited and includes a montage before the main interview. There is a break in the sound near 00:30 and music under the question at 01:14. The final syllables of that question are unclear. The separate Zeteo account relies on captions and two published texts. It makes no claim to have verified disputed wording by ear.

## Reproduce the checks

Run the following from this directory using Python 3.9 or later. No network access is required.

```sh
python3 -B check.py
```

This checks the indexed figures, selected qualifiers in the source language and consistency of the file information. It reports a residual of 690 in the national figures, a Zanjan subtotal of 12, a difference of 48 in the February account, a December county sum of 246 on the 21st and 250 on the 22nd and 62.7% admitted to Foundation services in November. It also checks the director’s separate figures for 236 civilian registrations and 14 members of the forces. For the smaller county groups the first check uses hand counts of three and six from the [local republication](https://t.me/asrsabzevar/155534?embed=1), counting [Torqabeh Shandiz as one county](https://www.tasnimnews.ir/fa/news/1405/01/13/3554992/) as in Tasnim’s identification of its governor. The arithmetic supplies no new classification.

With access to the exact saved sources and Poppler’s `pdftotext`, supply the directory containing the files named in the index.

```sh
python3 -B check.py --sources /path/to/captures
```

This second check recounts those county groups by the listed separators, compares SHA-256 digests and finds each passage within the named file, on the stated page for the PDF. It reads paragraphs in the DOCX and parses HTML text. It normalizes decimal digits, Arabic and Persian variants of kaf and yeh, spacing and directional marks. The saved HTML can include surrounding site content. Read the article itself at the cited location. A fresh visit can return different bytes, especially for news pages and archive replays. A digest identifies the saved file. Neither check authenticates a document, verifies translations, tests audio or establishes the truth of a speaker’s account.
