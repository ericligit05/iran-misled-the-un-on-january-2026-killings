# What the authorities said

[Findings and calculations](README.md)

| Record | Passage | Relevance |
|---|---|---|
| [President’s Office, 1 February](https://president.ir/fa/163429) | News 163429. Find «سامانه سازمان ثبت احوال» and «علت اختلاف 131 نفر» | The office says it compiled the Legal Medicine Organization’s names and matched them against civil registration. It announces 2,986 and acknowledges 131 unresolved cases. |
| [President’s Office, 3 February](https://president.ir/fa/163442) | News 163442. Find «با تکمیل و اصلاح لیست اولیه» | The deputy for communications reports publication of details for 3,039 after completing and correcting the first list. |
| [Government announcement in Mizan, 3 February](https://www.mizanonline.ir/fa/news/4879985) and [government channel](https://t.me/PadDolat/168979) | In Mizan find «کارگروهی مستقل». In the post see the second and third paragraphs | The service says the supplementary list was updated and updates continue. It invites reports through “If a name has been left out” and promises review by an independent working group. |
| [Geneva mission to OHCHR, 18 February](https://spcommreports.ohchr.org/TMResultsBase/DownLoadFile?gId=39605#page=3) | Cover and enclosed comments, printed p. 2, PDF p. 3, third bullet of “Claims Regarding Fatalities and Injuries” | The High Council for Human Rights says all names were published. The statement leaves the publication venue unspecified. |
| [Iran’s 27 February letter](https://documents.un.org/api/symbol/access?s=S/2026/363&l=en&t=pdf#page=1) | A/80/717–S/2026/363, p. 1, paragraph beginning “The consequence” | This letter gives the total as 3,117 casualties. The UN circulated it on 27 April. |
| [Iran’s March note](https://documents.un.org/api/symbol/access?s=A/HRC/61/G/2&l=en&t=pdf#page=2) | A/HRC/61/G/2, annex, p. 2, first three paragraphs | The text refers to names and identities, calls the data verified and attributes the 3,117 killed to the Foundation of Martyrs and Veterans Affairs. It asks for identities behind competing totals. |
| [President’s website, 25 September](https://pezeshkian.ir/ID/41441) | Written interview account, find «کد ملی همه کسانی» | The president invokes the published ID numbers. This is the site’s publication date. |

Persian passages are identified by searchable phrases. The English descriptions are translations or summaries of the written records. The UN records above are in English.

## Edition fingerprints

SHA-256 digests of the copies checked on 30 December 2026 UTC appear below. Dynamic pages can change after capture. The confidential evidence includes the captured documents and the full source register.

| Record | SHA-256 |
|---|---|
| First notice | `3216aa271993cf14442705b144237ce68bd3904f2bd71446dc2d4807951e7f1e` |
| Correction | `f782829d73843c2f1af0bc8361f7e6fef592614149eb352c1f6c78c76be4deeb` |
| Government post, embedded view | `9184284afc30ceb1833391e9283a5271d5f6c6f4e5972af13498c9f01e1a5796` |
| UA IRN 1/2026 reply | `0845f21dd314d0bf3a11c1a30cab436c84d230a91b2f814626f0dbf9e343f727` |
| A/80/717–S/2026/363 | `6a0ab8e03b3e93d9140ea40e8b37da9dbb9048a3ab31be37f32b4d72e39c3cb8` |
| A/HRC/61/G/2 | `e4f17fc24d8ab30e2de421e877b0b643d1165a7fc97263222bbfc5f76dec6bc1` |
| Written interview account | `821e818ddb543ca1a886f00b86ba5f08f291122565a83c75bc86813fa5b12521` |
| Revised list in PDF | `586eb8d1b85dc98578bbd78833871d160574e64239cca7f9be775fd022a102e2` |

## Local reporting

Diyar Mirza reproduced announcements from Rasht and Rudbar on 4 February, from Lahijan and Shaft on 6 February and from Langarud on 7 February. Gil Khabar’s roundup dated 7 February contains additional material, including some images added later. Khomam News attributed five entries to the provincial government on 3 February. Two local outlets reproduced the Rudsar list on 4 February. A second copy of a release does not represent a second official assessment.

The linked national notices establish what the authorities said. Local publications contain complete identification numbers and family details. Their original links, photographs, transcripts of the fields used and numbered decision records are available for restricted verification.

## Recovering the original workbook

The [same presidential download address](../VERSIONS.md) served two editions. The first notice now leads to the revision. The 3 February announcement refers readers to a government portal. We compared the file archived from that address on 1 February at 17:41 UTC with the files preserved by Mehr, ILNA and Fartak. All three copies match the archived workbook byte for byte, including the order of its internal text table. Each contains 370,688 bytes. The SHA-256 digest is `093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e`.

The ISNA copy has identical cell values but different bytes. The restricted source key supplies the original archive, the Mehr copy and the ISNA copy. These are copies of the same list.

## Two government channels published the first list

We recovered the two 1 February attachments from the verified Bale channels for [Presidency News](https://ble.ir/s/president_iran) and the [Government Information Service](https://ble.ir/s/paddolat). We checked each post against the channel history, including its caption, timestamp, file address and byte count. The times below are UTC.

| Publisher | Post on 1 February | Recorded last save | Bytes |
|---|---|---|---:|
| Government Information Service | 14:04:04 | 1 February, 13:48:15 | 132,076 |
| Presidency News | 14:22:36 | 31 January, 08:30:26 | 131,288 |

The file posted later records an earlier save. The two XLSX files, the first XLS and the revised XLS all record 30 January at 16:49:25 as their creation time. Those timestamps describe the files, including properties a later save can inherit. They cannot date individual edits.

The [saved sort](layout.md#an-earlier-file-preserves-a-sort-by-surname) appears in the Presidency News copy. The Government Information Service copy and the first XLS have the same last print time, 1 February at 12:51:08. Their printer settings match exactly. All 11,902 references to text point to the same positions in all three copies of the first list. This ties the publications together without identifying which copy came first.

| Attachment | SHA-256 |
|---|---|
| Presidency News | `dcf4a39be89c88037904181381cf8e363e1deefe94cc6083f70662cc98f0cd4d` |
| Government Information Service | `39ee7bd6d2173623de326f0ccb12d21dfafa542de7889d58d478864f02561894` |

To repeat the comparison, run [editions.py](editions.py) with the four preserved files. Give the paths in this order, using the restricted copies in place of the example filenames.

```sh
python3 -B editions.py first.xls revised.xls presidency.xlsx pad.xlsx
```

## A second spreadsheet dated 3 February

Common Crawl preserved the President’s Office file catalogue on 15 September, 11 October, 18 November and 5 December 2026. All four captures give the following modification times for 3 February, in UTC.

| File | Time | Bytes |
|---|---:|---:|
| Plist.pdf | 13:53:09.351 | 388,387 |
| list.xlsx | 13:53:09.387 | 161,446 |
| list.xls | 14:00:29.047 | 427,520 |

Only 36 milliseconds separate the first two times. The catalogue establishes that an additional workbook existed. Its contents remain unknown. Obtain that workbook, the underlying records and the export instructions. Compare them with [the saved sort and formatting records](layout.md) before opening or resaving the originals in Excel.

For verification, the restricted source register gives the positions of all four archived records, the relevant fields and their digests. The dates above describe the files on the server. They do not date the work of the compilers.

## Checking the visible cells against a second publication

[Factnameh’s comparison of 6 February](https://factnameh.com/fa/fact-checks/2026-02-06-iran-islamic-republic-deceased-list) links CSV exports of both editions. We compared the cells in order, including both header rows, displaying the sequential row numbers as integers. **All 11,944 cells in the first sheet and all 15,195 in the second agree with the corresponding exports.** The sequence of 97 appears in the CSV comparison too. Only the workbooks preserve Excel’s internal ordering and cell formats. The restricted register-copies directory contains both exports, source addresses and the comparison script.
