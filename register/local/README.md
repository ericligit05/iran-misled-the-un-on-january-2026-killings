# Two names disappeared together. Separate local records support both.

Iran’s first presidential list of people killed in the January 2026 unrest gave two people with different names and different fathers the same last six digits of a national ID. Two days later the President’s Office revised the list. Both names and the shared ending disappeared.

An announcement in Gilan province issued three days after the revision gives one person’s full name, father’s name and the five final digits specified in the announcement. All agree with the first national entry.

A municipal cemetery record matches the other entry on given name, surname and father’s name. The surname occurs only once in the 32,200 municipal records examined. The municipality records a death on 9 January. Its record gives neither a cause of death nor a national ID.

**The two local records make it difficult to explain the pair as two entries for one person.** The revised file does contain a shorter form of the second name. That entry has a different father and a different ID ending. It was already a separate entry in the first file.

The national files show only six digits. Two different national IDs can share an ending. The files give no reason for the removal or indication of whether either person still counted toward the official toll.

The second check covers more than a name search. When we retrieved the municipal records again, the entire run of 200 records containing this entry reappeared in the same order, shifted by 150 places. [How the municipal records were checked](../../cemetery/README.md)

## The revision dropped both names in all seven pairs

We checked all 2,960 entries in the first list that gave a first name, surname and father’s name in separate fields. **Seven pairs shared an ID ending even though the first names, surnames and fathers’ names all differed. The revision dropped all 14 names.** They account for 14 of the [19 names lost when repeated endings disappeared](../README.md#how-the-lists-changed).

| What repeated in the first list? | Groups | Entries | Entries retained with all four fields |
|---|---:|---:|---:|
| Full name, with different ID endings | 26 | 53 | 53 |
| ID ending, with different full names | 7 | 14 | 0 |
| Both full name and ID ending | 4 | 8 | 4 |

The 53 entries sharing a name but carrying different endings formed 25 pairs and one group of three. Within each group the fathers’ names differed, and the office kept every entry. Where the full name and ending both repeated, the office kept one entry from each pair. It may have set the seven pairs with conflicting details aside for review.

**Fars reported problems merging files.** On 1 February [Fars](https://t.me/farsna/409955) reported that the errors had been attributed to haste and the difficulty of merging data from several sources. It did not identify who gave that explanation. The [same evening’s republication by Entekhab](https://www.entekhab.ir/fa/news/907931) preserves that explanation. The Fars post carries an edit notice.

Across all 2,985 entries, only 25 use the Persian forms of yeh (ی) or kaf (ک) in a name field. In 24 cases an entry without those forms has the same ID ending. After standardizing the spelling, 22 full names match. In the other two cases the shorter name forms the beginning of the longer one. That pattern supports a merge of files with different spelling conventions. None of the 14 entries in the seven pairs with different names uses those letter forms.

**The revised spreadsheet contains an Excel rule that checks for repeated ID endings.** The first spreadsheet had no such rule in the ID column. The main rule compares 3,036 of the 3,038 entries. Two other rules each check a single cell against itself. Applying those rules to the first list in its original order would flag all 63 entries with repeated endings. The files do not say when the office added the rules or whether anyone acted on them.

We formed the groups using the first list alone. We ignored spaces and formatting marks and treated the Arabic and Persian forms of yeh and kaf as equivalent. We also searched all revised rows for each full name with the two name fields joined. A [broader spelling check](../METHOD.md#comparison-rules) gave the same results. One of the seven endings occurs on an additional row with blank fields in the first list. We excluded that row from the comparison.

Run [the comparison](../repeats.py) from the register directory with the [two original workbooks](../README.md#recompute-the-national-figures-from-authorized-copies). The program reads the conditional formatting rules and checks their `COUNTIF` formulas before testing the two lists.

```sh
python3 -B repeats.py first.xls revised.xls
```

## What would resolve the case

Investigators can ask the President’s Office for the two original civil registration checks, the reasons for each change and the corresponding records in the count of 3,117. If either name was corrected, the office could identify its replacement in the revised file.

The [revised list](../README.md#the-government-pdf-and-spreadsheet-give-the-same-3038-entries) has 3,038 entries. Both people could be among the deaths already counted. The President’s Office acknowledged identification and civil registration problems on 1 February. Two days later the government [invited further corrections](https://www.mizanonline.ir/fa/news/4879985). The names, row numbers, local sources and detailed comparisons are reserved for confidential review.

[Did the count include people who died later?](timing.md)
