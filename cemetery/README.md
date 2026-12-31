# In Isfahan’s cemetery register, 194 of 214 matches to Iran’s list fall out of death-date order

In Isfahan’s municipal cemetery register, 214 entries dated 8–10 January 2026 match both editions of Iran’s death list on three name fields. **For 194 of those entries, at least ten people recorded as dying exactly three days later have lower register numbers.** The register gives no date for the issue of a burial permit or the release of a body.

To check 8 January, sort the 27 entries dated 11 January by number. Of the 40 matches dated 8 January, 38 have a number higher than the tenth in that sorted group. Repeat for the next two days. A [fresh check of the municipal service](METHOD.md#the-register) found every entry in these three comparisons unchanged. [See the grouped counts](date_pairs.csv)

| Recorded death date in 2026 | Date compared | Entries on the later date | Name matches above the tenth number |
|---|---|---:|---:|
| 8 January | 11 January | 27 | 38 of 40 |
| 9 January | 12 January | 28 | 98 of 105 |
| 10 January | 13 January | 27 | 58 of 69 |
| **Total** | | | **194 of 214 (90.7%)** |

We compared the register’s 1404 series with the presidency’s workbooks archived on 1 and 6 February 2026. After standardizing letter forms, marks and spacing, we required an exact match on given name, surname and father’s name. Each combination had to occur just once in each source. Different people can share those names. Of the remaining 113 entries, 38 met the same ordering test. Those 113 include ambiguous matches and names found in only one edition. They cannot serve as a count of omissions. [How the names were compared](METHOD.md#comparing-the-two-lists)

**The result holds when we require a grave number on both sides.** This leaves 77 of the 214 matches. In 70 cases, at least ten people with grave numbers and death dates exactly three days later still have lower register numbers. [Repeat the comparison](METHOD.md#which-deaths-fell-after-9-january)

The dates also raise a separate question. [Which deaths did Iran count in the toll of 3,117 that the Secretary-General attributed to 8 and 9 January?](../classification/accounts.md#which-days-did-the-3117-cover)

## The pattern appears in 202 of 239 entries under 50 and 2 of 48 aged 65 or older

For comparisons over longer periods, count an entry if at least ten lower numbers carry dates of death **three or more days later**. This gives the same 232 entries for 8–10 January as the three direct comparisons. Even at a seven-day gap, 51 of the 214 name matches meet the test. The gap measures the time between recorded deaths.

| Recorded date of death | Under 50 | 65 and older |
|---|---:|---:|
| 21 March 2025 – 7 January 2026 | 35 of 852 (4.1%) | 40 of 4,556 (0.9%) |
| **8–10 January 2026** | **202 of 239 (84.5%)** | **2 of 48 (4.2%)** |
| 11 January – 4 February 2026 | 7 of 77 (9.1%) | 3 of 391 (0.8%) |

Among those aged 50–64 on 8–10 January, 27 of 39 met it. One entry lacked a birth date. The age and name comparisons overlap. Of the 190 entries under 50 that matched both editions, 171 met the rule.

**Could transfers explain it?** Among people under 50, the pattern appears both with a recorded grave number (71 of 86) and without one (131 of 153). At a seven-day gap the figures are 6 of 86 and 48 of 153 respectively. A missing grave number alone cannot establish a transfer.

**Could the volume of deaths explain it?** Counting across the Iranian New Year brings in one more January entry. Now 203 of 240 under 50 meet the rule. In 1,333 other three-day windows, the largest such count was nine, among 72 under 50 on 26–28 March 2026. No other window had as many deaths as 8–10 January. A backlog affecting cases needing forensic examination remains possible. [Comparison periods and thresholds](METHOD.md#other-periods-and-thresholds)

## What the municipality could establish

All 161 saved pages specify descending order by a field called `RegDate`. Within the 1404 series, the numbers decrease in exactly that order across 8,575 entries. The pages omit the values of `RegDate`. They do not say when a number is assigned, or whether staff can reserve numbers or enter cases in batches.

Isfahan’s municipal Cemeteries Organization could identify the event that creates each number and supply the original entry and amendment logs. Compare those times with the Legal Medicine Organization’s intake and clearance times, the municipality’s burial authorizations and the dates of handover to families. That comparison could distinguish a delay in entering records from a delay in releasing bodies.

## Check the arithmetic

In [the grouped counts](bins.csv), find `jan_paired` with a gap of 3. The three columns for ten or more lower numbers give **23 + 71 + 100 = 194**. All six columns give **214**. To check the tables and compare thresholds, run `python3 verify.py` with Python 3.10 or newer. [The script](verify.py) works offline. Repeating the name match and serial comparison requires the protected source records. [Sources, exclusions and checks](METHOD.md)
