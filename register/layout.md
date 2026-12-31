# The first two additions in surname order account for both formatting exceptions

The revision lists the dead by the ID digits it displays. Its internal records also preserve evidence of work in a different order.

The revision keeps all 48 style names from the earlier workbook and adds one, “Normal 3”. Only [95 of the 97 additions](sequence.md#does-the-workbook-preserve-a-separate-batch) use this style. In each it covers all three name fields and the ID. **Why do the other two look like earlier entries?**

We put the revised list in surname order, as in the first edition. When two surnames were identical, we kept the entries in their published order by ID ending.

1. **The two exceptions came first among the 97.** In both, the formats of all three name fields and the ID matched the row immediately above. The first combination was common to 2,939 of the 2,941 retained entries. Only one retained entry had the second combination.
2. **Both landed on the only two cells the workbook checks for duplicate IDs in isolation.** A single rule compares all the other ID cells with one another. Each exception would fall on a separate rule that compares one cell with itself. Such a rule cannot flag a duplicate. In the published order, both isolated checks fall on retained entries.

**Two settings trace the second match back to the first list.** Only one surname cell in the first list used “Shrink to fit”. Only one father’s name cell specified left-to-right reading. Both were in the same row. The revision preserves that entry word for word. Just one other row now has either setting. It has both. In surname order, it sits immediately below the original entry. The two share a surname. Their given names, fathers’ names and numbers differ.

Copying the formatting of the row above could explain both observations at once. [Microsoft explains](https://support.microsoft.com/en-us/excel/use-conditional-formatting-to-highlight-information-in-excel) that its Format Painter can create a new conditional rule on the cells it changes. See “How pasting, filling, and the Format Painter affect conditional formatting rules”. The rules do not establish who applied the formatting or whether anyone examined the underlying numbers. They point investigators to a particular working version to seek, **the combined list in surname order before the final sort by ID**.

## A separate check on the order

Excel stores distinct text values in a shared table. We noticed a group of names containing the honorific «سید» followed by a space. We took every such text value used just once in the three name columns. That restriction gives each value an unambiguous position on the worksheet.

The 64 values came from 56 rows. Only one of those rows belongs to the 97. Reading the name fields in surname order reproduced **all 64 positions** in their relative order in the internal table. Reading them in the published order reproduced one.

The text also gives us a way to check how ties were resolved. Of the 56 rows, seven share one surname and eight share another. All 15 were already in the first list with unique ID endings. Compare each pair within these two groups. In all 49 comparisons the internal text follows the order of the published ID endings. Keeping the order of the first list instead would reverse 33 of the 49. The comparisons come from just two groups. They support the suggested order within surnames but cannot establish how every tie was resolved.

## An earlier file preserves a sort by surname

We recovered the 1 February workbooks from two government channels on Bale. [The President’s Office copy](SOURCES.md#two-government-channels-published-the-first-list) is byte for byte the file linked by [Avash News](https://www.avash.news/statement-from-the-office-of-iranian-president-regarding-the-january-2026-incidents/). The Government Information Service posted a different file. We compared all 11,944 cell positions in each copy, including blanks, with the original presidential XLS. **Every value agrees. The same 6,296 strings appear in the same internal order.**

The President’s Office copy preserves a sort setting. In `xl/worksheets/sheet1.xml`, the range covers the three name columns (`A2:C2990`). The surname column supplies the key (`B124:B2990`). Column D holds the ID numbers and lies outside that range. Both ranges extend four rows past the data.

Sorting only the names could put existing numbers beside the wrong people. **It could not generate 97 numbers absent from the original file.** We found the setting in the earlier edition. It does not show whether a sort ran after someone added the ID column.

The other copy lacks that sort setting. Its recorded print time and all 1,320 bytes of its printer settings match the first XLS. The two channels therefore give investigators a way to locate different saves of the same data. Seek the copies sent to each publication desk and the working file kept before the revision. The [presidential catalogue](SOURCES.md#a-second-spreadsheet-dated-3-february) identifies a separate 161,446-byte workbook dated 3 February.

## How to repeat the comparison

Use the [two original workbooks](SOURCES.md). The [program](layout.py) reads the files without opening them in Excel or saving a new version. It derives a letter order from the first differing character in each pair of consecutive surnames on the first list. It ignores zero-width non-joiners and retains spaces. All four character orders consistent with those comparisons give the same order for the revision. This method avoids relying on the language settings of a particular computer.

One exception has a unique surname. The second shares its surname with two retained entries. Reversing the tie order would put it two rows earlier. Both exceptions would still be the first two additions in surname order. The exact second position depends on how the tie is resolved. None of the 64 text values tests that particular tie.

The calculation compares all four cell format indices within the revision. Across editions, it checks [the cell alignment settings](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-xls/671c8577-901f-4215-9ebf-6f5890e5896d), including [the reading direction](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-xls/dd395a85-6ae7-49cd-ae94-18bab51e5357). It reads the [conditional formatting ranges](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-xls/03ae6098-bdc2-475b-ba2c-b8aef7882174) and checks the formulas. For the text comparison, read given name, surname and father’s name in that order within each row. The program also checks the eight-cell rule in the father’s name column. In the first edition it ends on the last row. In the revision it ends 104 rows above the last row. That is also [how far the new sequence extends above the old final value](sequence.md). A formatting range can be edited. The two distances agree, but they cannot tell us how many records anyone added or deleted along the way.

From this directory, with [the register dependencies](requirements.txt) installed and `register` set to the investigator copy, run

```sh
python3 -B layout.py "$register/originals/national/first.xls" "$register/originals/national/revised.xls"
```

Expect two additions at the isolated checks, two matches to the preceding formats and 64 matching text positions in surname order against one in print. [Return to the register](README.md)
