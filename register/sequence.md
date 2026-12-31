# The 97 new ID numbers follow the last entry of the original list

Iran published only the last six digits of each national ID. The original spreadsheet ended with a number smaller than the endings in 1,293 earlier rows. In the revision, **every new ending falls between 2 and 104 above that last number.** The rest of the revised list contains 2,941 distinct endings from the first file.

**The first list contains three pairs of consecutive ID endings. No three endings are consecutive.** We checked all 2,985 entries after sorting the numbers, so the original order of the rows makes no difference.

On 3 February Iran added 97 ID endings. **Of those, 84 fell within 85 consecutive numbers.** The last 84 additions form two runs, 55 consecutive numbers in E1674–E1728 and another 29 in E1729–E1757. Between E1728 and E1729 the ID ending increases by two. We found the same values in [separately published copies of the two lists](SOURCES.md#checking-the-visible-cells-against-a-second-publication).

<img src="../exhibits/plate-07.jpg" width="620" alt="Iran said the six digits beside each name on its list of the dead came from that person’s national ID. All 97 new endings in the revision fit within 103 numbers. Only one number separates runs of 55 and 29 consecutive endings.">

All [15 new ID endings we could check by name](README.md#we-matched-names-first-and-checked-numbers-second) fall within these 84. **None matched the local record.**[^ids] We checked ten entries from Rasht and two from Shaft among the first 55, then one from each of Rasht, Shaft and Rudsar among the next 29. We compared six digits for each of the 12 names from Rasht and Rudsar and all five available digits for the three from Shaft. At least five digits differed in every case. [Reproduce the comparison](id_check.py) and [check the counts](id-check.json).

[On 1 March, Foreign Minister Abbas Araghchi](../publication/README.md#the-challenge-in-the-speakers-own-words) defended the figure of 3,117 by saying that Iran had published every name with an identification number. He challenged critics to add one name.

Each mark represents one possible six-digit ending, in numerical order. A coloured mark means the value occurs at least once. We moved a window of 103 consecutive values across each file and drew the fullest window in each. The two windows start at different numbers. **In the interval the 97 now occupy, the first edition had no entries at all.**

We chose 103 because it is the distance from the smallest new ending to the largest, counting both. The consecutive groups among the 97 additions have lengths of 2, 1, 10, 55 and 29, in that order. The ID ending increases by one in 92 of the 96 steps from one entry to the next, by two in three steps and by four in one. That leaves six unused values between the first and last additions. The first new ending is two higher than the final ending on the original list.

## Was it just the sort order?

The revised sheet is sorted by number. Sorting can put similar numbers next to each other. It cannot account for 97 of the 103 possible values being present, or for the way those numbers relate to the last entry in the earlier file.

The workbook stores a second order that readers do not see on screen. Excel files of this type keep a shared table of text values. The cells point to positions in that table. Reading just the ID strings in table order gives three results.

1. All 2,941 surviving endings keep the same relative order as in the first file.
2. The last of those belongs to the last person listed in the first file. The 97 additions follow it, already in numerical order.
3. Start at that person's row in the revised sheet. For 97 consecutive steps, moving down one row also moves exactly one place forward in the stored order of ID strings. **That happens nowhere else in the remaining 2,940 steps.**

## Does the workbook preserve a separate batch?

**The revised workbook begins its internal table with all 3,624 text values that survive from the first edition, in exactly their original order.** The next 112 values consist of the 97 new numbers and 15 new strings from name fields. Each of those 15 strings occurs in just one cell and immediately precedes the ID for its own row. No single-use name field appears there for any of the 2,941 retained numbers. This test concerns the layout of the file. The [15 local comparisons](README.md) use different criteria.

The formatting changes across whole rows. In 95 of the 97, the given name, surname, father’s name and ID share the Excel style “Normal 3”. All four fields in every retained entry use “Normal”. The row counter uses “Normal” throughout. Both styles store the ID as text. The [published PDF](SOURCES.md) repeats the new numbers in the same order.

Together these features support a separate import into the earlier file. An import can preserve both the order of a source list and its formatting. The internal table cannot tell us who supplied the batch or when the numbers changed.

**The two exceptions rank first and second among the 97 additions in surname order.** Each then matches the formatting of the row immediately above it. These are also the only two positions in the ID column where Excel’s duplicate check compares a cell only with itself. [Reconstruct the order and check the two exceptions.](layout.md)

**We believe the compilers used a counter to supply the new numbers.** The President’s Office labelled them as the final six digits of national IDs. Compare the supplementary list as received with the last working file before masking and the first export afterwards. That comparison can establish at which step the published numbers appeared.

## The independent check

We matched names before looking at any ID. [All 15 checks in the new group fail](README.md). In the 11 Rasht cases with complete IDs, the [order of the full numbers](../publication/README.md#the-names-follow-the-full-ids-even-though-the-digits-disagree) reproduces the order of the published entries. Request the original mapping to the civil register and the instructions for handling records that could not be matched.

## Reproduce the figure and the order test

[The plotted values](strips.json) are offsets from the left edge of each strip, starting at zero. [The calculation](runs.py) reads the original spreadsheets. [The storage test](storage.py) reads the shared string table independently. It also accepts the preserved ISNA copy of the first workbook.

From this directory, after installing [the pinned packages](requirements.txt), point `register` to the investigator copy containing `MANIFEST.csv` and `originals`.

```sh
python3 -B runs.py "$register" > observed.json
diff -u strips.json observed.json
python3 -B storage.py "$register/originals/national/first.xls" "$register/originals/national/revised.xls"
```

The comparison should produce no difference. The storage test should report 3,624 preserved text values, 112 following strings and 95 rows with the distinct style. Expect 2,941 retained ID strings, 1,293 rows above the final entry in value, 97 consecutive steps and zero further matching steps. The public [verification program](../verify.py) checks the counts and spacing in the supplied data without access to the nominal files.

[Return to the findings](../README.md)

[^ids]: One more name in this sequence appeared on the Shaft list. That entry gave no usable ID digits, so we excluded it from the comparison.
