# Could the numbers have slipped onto the wrong rows?

**Moving the numbers to different names cannot resolve any of the 15 conflicts.** We compared 85 Gilan records with usable ID digits against the revised national list. We matched full names first and required the father’s name to agree wherever the local record supplied it. Fifteen fall among the 97 new endings. We searched for their local endings under every name in both editions. None appears anywhere, even after shortening every comparison to the last five digits.

| Matched records | Records checked | Agree on the matched row | Found under any name in the revision | Most that can match if each national row is used once |
|---|---:|---:|---:|---:|
| New endings | 15 | 0 | 0 | 0 |
| Carried-over endings | 70 | 64 | 65 | 64 |

We used the last six digits where both records supplied them and five elsewhere. One local ending appears twice among the comparison records. Both searches find the same national row. Allowing every number in the workbook to move cannot improve on the **64 agreements** already found by name.

## What if two people shared a name?

In 24 pairs the local record provided the father’s name and it matched. The ID endings agreed in 18 of the 20 pairs with a retained number. All four new endings conflicted. Three local records in Shaft supplied five digits and all five differed. In Rudsar five of the six digits differed.

The [other 11 pairs with new numbers](../../publication/README.md#did-the-numbers-agree-when-the-names-matched) come from Rasht. Its sheets give no fathers’ names. They give all ten ID digits. In six pairs none of the six published digits matched in the same position. In five pairs just one matched. Across all 15 comparisons that makes nine with no digit in common in the same position and six with only one.

The full names could still refer to different people in individual cases. Namesakes would have to explain why the same matching rules produce such different results for numbers carried over from the first list and numbers added on 3 February.

Using five digits for everyone, 65 of 70 carried-over comparisons agree on the matched row and 66 find an ending anywhere in either edition. At most 65 can match different national rows. All three counts remain zero for the 15.

## Could the compilers have copied the wrong six digits?

**For nine of the 11 names in Rasht, the revised list includes a nonzero digit that appears nowhere in the full local ID.** Even if someone could copy any digit more than once and pad the result with zeroes, those nine numbers could never come from the IDs Rasht published. None of the 22 retained numbers failed that test.

| What would the clerk be allowed to do? | Impossible among 22 retained numbers | Impossible among 11 new numbers |
|---|---:|---:|
| Copy the last six digits as stated | 1 | 11 |
| Pick any six positions and rearrange them | 1 | 10 |
| Also repeat any digit and add zeroes | 0 | 9 |

We then dropped the requirement that the names match. We used **all 111 local records presented as full ten-digit numbers**, even the four that failed the check digit. We tried reading six digits from each number in either direction, starting anywhere. We then allowed gaps as well, keeping the selected digits in their original order or reversing them. That gave 31,770 distinct six-digit strings. **None matched any of the 97 new numbers.**

This second test allows a change of rows. It does not allow arbitrary rearrangement of digits within a row. It rules out copying the wrong six positions from these particular records in either direction.

## What explains the six disagreements in the comparison group?

We inspected the six discrepancies among the 70 retained endings. The following table applies the same exclusions to all 85 pairs, including those that agreed. Each pair appears once, under the first applicable condition.

| Condition | Agreed among retained numbers | Agreed among new numbers |
|---|---:|---:|
| The local source gave only part of the number | 23 of 25 | 0 of 4 |
| The full number failed the check digit test | 1 of 3 | None to check |
| The local name or number appeared more than once | 1 of 2 | None to check |
| The national entry lacked at least one of the three name fields | 0 of 1 | None to check |
| All remaining comparisons | **39 of 39** | **0 of 11** |

After the first three exclusions, the digits agreed in 39 of 40 cases with an original number and none of 11 with a new number. In the one remaining discrepancy among the 40, the national file puts the whole name in the surname column and leaves the given name and father’s name blank. All 97 additions have all three fields. We checked for repeated local names and numbers across all 178 entries. We devised this test after seeing the discrepancies, so we keep **64 of 70 against 0 of 15** as our main result. The table describes the records. It cannot establish which office made an error in any particular case.

[Aggregate results](../extraction.json) and [reproduction script](../extraction.py). From the register directory, run `python3 -B extraction.py "$register"` with the protected register directory as the argument. The program reads the two original national workbooks and the local transcriptions. It checks their digests and prints totals only. The Rasht test uses the [same 33 exact name matches](../../publication/README.md#did-the-numbers-agree-when-the-names-matched) as the order comparison.

## Could a common adjustment explain the differences?

Suppose the same number was added to each local ending and the 97 new numbers were then sorted separately from their names. For each of the 15 local endings, we calculated how much would have to be added to reach each of the 97 new endings. We let a five-digit field roll over at 100,000.

All **1,455 differences are distinct**. A single adjustment therefore explains at most one match, even if we let every entry change rows. This leaves open the possibility that a different set of numbers replaced the original field.

## What kind of series fits?

If a clerk numbers 97 records consecutively and then appends a check digit, dropping that final digit should recover 97 different serial endings. Dropping it here leaves only **12**. Seven of those 12 occur with every possible final digit. Among the 2,941 carried-over records, the same five digits before the last occur at most twice.

This rules out a single consecutive counter with a check digit appended at the end. Different hidden parts could give the same visible characters before the last digit. The published digits alone cannot establish whether a given national number is valid.

An ordinary counter incremented directly, with some positions skipped, could produce the observed pattern. The gaps cannot establish how many records were created or removed. Compare the exported field with the corresponding IDs in the underlying register before using a mismatch to exclude a possible identification.

[Aggregate results](results.json) and [Reproduction script](check.py).

Run `python3 -B check.py "$register"` with Python 3.12 and xlrd 2.0.2. The protected register directory contains two original workbooks and two tables with masked comparisons. The script verifies all four input digests and prints counts only.
