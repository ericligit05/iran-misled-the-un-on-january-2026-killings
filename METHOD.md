# How to check the evidence

Start with the [two editions of the death list](register/SOURCES.md), the [broadcast passages](broadcasts/PASSAGES.md) or the [photographs](photographs/README.md). For a statement in Iran’s report to the United Nations, select the page in the [concordance](concordance/README.md). The report is Iran’s submission. Its circulation under a UN document number establishes which edition was circulated.

## What the comparisons add

Faraz reported repeated numbers and later published a reader’s account of 19 missing names. [Iran Human Rights](https://iranhr.net/media/files/IHRNGO_Farsi_Report-The_January_2026_Protest_Killings_in_Iran-V2.pdf#page=23) also identified 19 missing names and reported discrepancies with provincial lists. The [register analysis](register/README.md) reconstructs every transition between the spreadsheets and tests where the differences concentrate. It pairs the names without seeing whether the digits agree. Comparisons within the same Rasht sheets, different spelling rules and a separate four-digit test check whether the finding depends on one matching rule.

The [child comparison](children/METHOD.md) starts with Iran Human Rights’ Persian list, checks both presidential files and tests competing ages. It preserves alternative matches. Two publications may rely on the same family report. The counts describe matches to records.

For the broadcasts we searched [timed text for 1,706 of 5,010 programme entries](broadcasts/METHOD.md) in a preserved catalogue for 7 to 13 January 2026. We extended the [search for the projectile interview and related passages](broadcasts/recovery/METHOD.md#what-was-searched-and-heard) to 1,413 further entries through 21 February. Transcripts located passages. We compared the spoken Persian, the on-screen text and the audio reused in later editions. The [time intervals and translations](broadcasts/PASSAGES.md) let a reader check what changed without relying on a transcript search. Multiple airings of one recording count as a single source for the underlying claim.

The [image comparisons](photographs/README.md) preserve poor as well as close matches at equal dimensions. A comparison of image descriptions connects the Persian text in a PDF figure tag to the photograph it describes. The [source pages](photographs/pages.pdf) retain the printed captions. They are extracts. Inspect the original PDF and Word file for the embedded descriptions.

Earlier reporting identified the broader change in state media language. [Prior reporting and the records compared here](REPORTING.md) distinguish those findings from the paired news passages, the recovered interview and the ministry’s use of earlier photographs.

## How to check a recording

The timecodes identify passages in particular editions. We searched timed transcripts, then checked the words against the recordings and compared them with the captions. A human reviewer checked every quoted passage against the recording.

Where a clip circulated on a messaging service, we looked for an earlier or longer edition. In [the recruitment interview](children/patrols/README.md) the short clip runs faster and ends before the officer explains how organisers would assign volunteers. In [the projectile interview](broadcasts/recovery/PASSAGES.md) the next day’s edit drops the recovery. In [Gilan](broadcasts/gilan/README.md) two bulletins carry one report. A second copy can establish which wording circulated. It does not independently confirm the events described.

[Identify the edition](VERSIONS.md) before checking a quotation. The dated version controls where a page has changed. The source notes give programme times, the original wording and the locations of disputed passages.

## Offline checks

From this directory with Python 3.11 or later, run `python3 -B verify.py`. No network connection or external package is required. It checks each listed digest and the calculations that can be reproduced from the included aggregates, tables and images. Expected results include 2,985 and 3,038 national rows, 97 new endings, 159 single name matches, 29 deaths in each selected set of broadcast counts and 194 of 214 cemetery matches above the specified threshold.

A checksum tests whether a file has changed since the manifest was made. It cannot authenticate statements, identify a speaker or prove that an online source was complete. Treat dates of publication, broadcast schedules, capture times and dates of events separately.

| To reproduce from underlying sources | Inputs and commands |
|---|---|
| Deaths before 8 January and the foreign minister’s denial | [Court file, interview and footage of the gate](chronology/checks.md) |
| Deployment and weapons permission in North Khorasan | [Officer’s account, recordings and time references](command/esfarayen/README.md) |
| Repeated IDs, names lost and state recognition | [Martyrs Foundation notices](register/memorials/README.md), [Two different people with a shared ending](register/local/README.md) |
| The two formats of the 3 February list | [Recheck every PDF field](register/README.md#the-government-pdf-and-spreadsheet-give-the-same-3038-entries) |
| An interview in the Mission’s report | [Compare 798 sound intervals and 152 image samples](broadcasts/recovery/METHOD.md) |
| Three photographs from 2022 | [Compare the news photographs with the Ministry’s two copies and the UN report](photographs/book/README.md#reproduce-the-comparison) |
| The foreign minister’s figures | [IRIB’s recorded qualification](classification/690.md), [Graphics and film frames](photographs/minister/SOURCES.md) |
| Statements on deaths among passers-by | [State Security Council interview and publication times](classification/timing/README.md) |
| Police orders and the risk to spectators | [Bojnurd sermon and state broadcasts](command/bystanders/README.md) |
| Identification of two men in Kahrizak reporting | [Matched audio intervals and both editions of the official list](broadcasts/families/record.md) |
| The Ministry’s extracts from UN statements | [Omitted paragraphs and comparison texts](statement/children/record.md) |
| The President’s review of 8 and 9 January | [Compare the recording, his office’s two accounts and the legal review](command/review/README.md) |
| Deaths on 8 January | [Police interview and conflicting injury reports](classification/forensics/january-8.md), [tests of dates and causes](classification/forensics/january-8-records.md) |
| Iran’s annual table of deaths by cause | [Three Statistical Centre editions and annual row checks](classification/forensics/checks.md) |
| Ages and changes in the Isfahan records | [Municipal comparison](children/municipal/METHOD.md) |
| National changes, Gilan comparisons and the four-digit test | [Matching rules](register/METHOD.md) and [source checks](register/README.md#check-the-aggregates) |
| Child lists and competing ages | [Inputs and commands](children/RUN.md) |
| Isfahan register order and comparison dates | [Cemetery method](cemetery/METHOD.md) |
| Recorded passages, frame extraction and repeated feeds | [Television](broadcasts/METHOD.md) and [command accounts](command/checks.md) |
| Decisions on recognition and responsibility | [Dated Persian passages and verification](classification/method.md) |
| Image objects, captions and comparisons | [Image method and dependencies](photographs/README.md#reproduction) |

## Source access and use

This edition gives the locations of findings without distributing nominal registers, identifying pairs of names and digits, or a key to individual cases. The first presidential notice now points to a replacement file. Compare preserved editions by digest. Some public sources identify individuals. For certain cases we give publication numbers or timecodes in place of direct links. Official sites and web archives can restrict access. The source tables and preserved extracts identify the edition used.

Investigators can request original files, competing matches, masked extracts and a separate case index under agreed terms. They should confirm the permitted use of each record before sharing it. Sources retain their respective rights. The extracts here are for review and attribution. No permission to republish third-party material or personal information is implied.
