# How the Isfahan comparison works

[Finding and tables](README.md), [Date pairs](date_pairs.csv), [Grouped counts](bins.csv), [Matches by period](correspondences.csv), [Other three-day windows](windows.csv), and [Offline check](verify.py).

## The register

The source is the Bagh-e Rezvan search service of the Cemeteries Organization of Isfahan Municipality. The preserved extract consists of 161 pages of 200 rows saved on 25 December 2026 UTC according to local file timestamps. The service reported 211,505 results. The 32,200 saved rows have distinct record identifiers and distinct combinations of series and number. Pages 155 and 161 are missing from the zero-based range 0–162, near the oldest end of the extract. The January 2026 entries in the 1404 series are on pages 36–42.

The collection script saved the result object of each response and did not validate the server’s TLS certificate. This limits source authentication. Two further saved reads of pages 34–47 contain the same 327 focal entries and reproduce every three-day comparison count using only those pages. The first set of pages is byte-identical to the corresponding pages in the main extract. In the other, the reported result total rose by four and page positions shifted. All three reads come from the same system.

On 30 December 2026 a further check with certificate verification enabled compared eight pages from the municipal service against the original extract. The service total had risen to 211,647. All 1,600 returned entries matched the saved entries field for field, including all 328 dated 8–10 January and all 82 used for the three later dates. The application manifest also matched byte for byte. These 410 entries have 410 distinct combinations of given name, family name and father’s name. This check covers the direct comparison. It does not authenticate every historical control or establish that the service covers every death.

Every page specifies `Search.SI = RegDate` and `Search.SD = desc`. The 1403, 1404 and 1405 series each run in strictly descending numerical order in the saved results. The earlier 1402 series has 17 adjacent increases. The label and sorting behavior support an administrative sequence. They do not tie it to intake, forensic clearance, permission to bury or handover.

## Counting lower numbers

Take series `04` and compare numeric `SNumber` values. Of 8,575 entries, 92 lack a usable death date and 59 give a death in the previous Iranian year. This leaves 8,424 with a recorded death in 1404. Use the full set of 8,424 for comparisons, even when the table describes a narrower age group or time period. For each entry, count every lower number whose death date is at least three calendar days later. Count the entry once if there are at least ten such numbers. The same lower number can contribute to several entries. Gaps in the numbering add nothing.

For the direct test, use only the third day after each date and find its tenth-lowest number. The two last columns in [date_pairs.csv](date_pairs.csv) count earlier entries below and above that number. All serials within the series are distinct. The later-day group is the same for every row for a particular date pair. The rows for different earlier groups overlap. Comparing all 327 entries one by one, restricting the later deaths to that single day changes no classification.

The focal dates are 18–20 Dey 1404. For example, a record dated 8 January qualifies if ten lower numbers have dates of 11 January or later. A seven-day test starts on 15 January for this record. No calculation assigns a registration date to anyone.

Age is the difference in Solar Hijri years less one if the birthday had yet to occur. An unknown age stays in all-age counts only. The three days give 239 under 50, 39 aged 50–64, 48 aged 65 or older and one unknown. The age comparison includes all causes. The source provides neither cause of death nor responsibility.

## Comparing the two lists

The Internet Archive preserved the presidency’s workbooks on 1 and 6 February 2026. They contain 2,985 and 3,038 data rows. They are editions of one list. In each, compare given name, family name and father’s name as **three separate fields** with the corresponding register fields. Normalize Unicode to NFC, standardize Arabic forms of yeh and kaf to Persian forms, and remove spacing, direction marks, elongation and short vowel marks. Require a nonempty exact match on all three fields, unique in all 32,200 rows and in each complete workbook. Require the published six-digit ending to agree between editions. The register supplies no corresponding national identifier. There is no fuzzy matching, phonetic matching or manual substitution.

Of the 327 January entries, 214 pass. A further five match only the first edition, seven only the second, one has a nonunique combination, and 100 have no matching combination. Keeping elongation and vowel marks yields 193 qualifying entries among 213 matches. In a separate check, one of 23,283 dated entries before 28 December 2025 and one of 6,981 from 28 February 2026 through collection also match both editions. This shows why even a unique match needs case verification. Those periods have different age and name distributions. They cannot provide an exact error rate.

[Matches by period](correspondences.csv) covers all 32,200 entries. The period between the two comparisons runs from 28 December 2025 through 27 February 2026. It is split into 8–10 January and all other dates. The table keeps undated entries and entries dated after collection separate.

## Which deaths fell after 9 January?

We repeated the comparison across all series. Of the 215 matches on 8–10 January in [the table](correspondences.csv), 69 have a recorded date of death of 10 January. Another 18 matches fall between 11 and 20 January, and none between 21 and 31 January. Requiring the given name and surname alone to occur just once as a pair in each of the three files leaves 64 of the 69 and 17 of the 18. The city gives no date of injury. The question is [how Iran defined the period](../classification/accounts.md#which-days-did-the-3117-cover).

Of the 19 matches outside the three focal days in the intervening period, one carries the date 8 February, after both lists appeared. That is one reason to verify dates and identities against the civil register. All 87 matches dated 10–20 January appear in the eight repeat reads.

We also repeated the three-day order test within series 04 using only records with a grave number on both sides. On 8, 9 and 10 January, respectively, 8 of 10, 43 of 45 and 19 of 22 matches exceeded the tenth-lowest number on the comparison date. The later groups had 19, 25 and 23 records. This rules out mixing records with and without a grave number as the sole explanation for the pattern.

[The program](dates.py) checks the preserved inputs and prints totals only. With Python 3.10 or newer and xlrd 2.0.2, supply the municipal page directory, the two [archived national workbooks](../register/SOURCES.md) and the 30 December municipal repeat log from the investigator copy.

```sh
python3 -B dates.py isf200 first.xls revised.xls reread.json
```

## Other periods and thresholds

The wider comparison orders 30,711 dated entries by series (02–05), then number. It allows the death year and series to differ. It excludes five dates after collection. Across years the focal total is 328, of which 233 qualify, including 195 of 215 three-field matches. Replacing the order with reversed page and row position or with the numeric record identifier preserves all 328 focal counts at three days.

| Other period | Entries of all ages | Under 50 meeting the rule |
|---|---:|---:|
| 8–10 January 2024 | 72 | 2 of 14 |
| 8–10 January 2025 | 73 | 0 of 6 |
| 18–20 Dey 1403 (7–9 January 2025) | 68 | 1 of 7 |
| 8–10 March 2026, most entries overall outside the focal dates | 147 | 7 of 61 |
| 26–28 March 2026, most entries under 50 outside the focal dates | 133 | 9 of 72 |

The Gregorian and Iranian anniversary dates coincide in 2024 and differ by one day in 2025. The rolling comparison considers every three-day window wholly inside 1 April 2023 through 30 November 2026. This leaves margins at both ends of the saved series. Every day in that interval has a recorded death. Removing all five windows touching 8–10 January 2026 leaves 1,333 overlapping windows. [The distribution](windows.csv) counts windows by the number of qualifying entries under 50. These are descriptive comparisons. The windows share records.

The original threshold comes from the project’s earlier serial-order analysis. It is one way to describe the order, with no clinical or statutory significance. At a three-day gap, raising the minimum from ten to twenty gives 178 of 239 under 50 and 2 of 48 aged 65 or older. Counting only lower numbers belonging to those aged 65 or older still gives 201 of 239 under 50 at the original threshold.

Iran’s [national cemetery regulation, approved 23 Khordad 1403, articles 1(6–7) and 16 and annex, reprint](https://hoghogh.ai/circulars/c-d82fddb0) distinguishes burial clearance, municipal authorization of the place of burial and electronic recordkeeping. It assigns specified deaths, including suspicious deaths, to Legal Medicine for clearance. The linked text is a republication of the cabinet regulation. It does not define this register’s numbering rule.

## Reading the files

Each row of [bins.csv](bins.csv) gives counts for one group and one minimum gap in calendar days. The six intervals for lower numbers are 0, 1–4, 5–9, 10–19, 20–49 and 50 or more. Groups overlap. Never sum different gap rows.

| Group labels | Meaning |
|---|---|
| `jan`, `before`, `after` | Main 1404 comparison periods in the [tables](README.md) |
| `all`, `u50`, `50to64`, `65plus`, `under40`, `under55` | All entries or completed age in the stated range |
| `paired`, `rest`, `strict` | Name matches, remaining entries, or matches keeping elongation and vowel marks |
| `grave`, `no_grave` | Presence or absence of a grave number |
| `jan8`, `jan9`, `jan10`, `g1`, `g2` | Individual January days or the two recorded gender codes |
| `year_age`, `older_comparators` | Simple subtraction of birth year or restricting the lower numbers to ages 65 and above |
| `cross_jan`, `jan2024`, `jan2025`, `dey1402`, `dey1403` | Wider series for the focal dates and anniversaries |
| `other1402` through `other1405` | Wider series by death year, excluding 8–10 January 2026. The first and last years have partial coverage |
| `max_records`, `max_under50` | Two March comparison windows in the table above |

## Source fingerprints

SHA-256 for the register covers the saved JSON files concatenated in increasing page order without separators. Each workbook digest covers the original binary. The protected records contain names and grave locations. The public files allow arithmetic checks without exposing those records.

| Source | SHA-256 |
|---|---|
| Isfahan, 161 saved pages | `3f2c9ad4d2c8c4a612f71c204dac728d2e0526fe05f6c4024eaac3a8f8aa3445` |
| Presidency, 1 February archive | `093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e` |
| Presidency, 6 February archive | `5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78` |
