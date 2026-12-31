# Reading the aggregate controls

[Return to the findings](README.md), [Counts](controls.json), and [Program](reconcile.py).

The public data preserve group counts. There is no row order, individual fingerprint or recoverable identifier in these tables. A restricted run generates the same controls while writing the case and candidate files separately.

| Field | Interpretation of each row or value |
|---|---|
| `national.transitions` | Number of times an ending appears in the first edition, times in the second, count of distinct endings with that transition |
| `national.gaps` | Difference between adjacent new endings in increasing order, frequency |
| `national.density` | Maximum distinct endings inside a window as wide as the entire new set, first and revised editions. The width is one plus the sum of step sizes times frequencies |
| `national.new_endings_contiguous` | All new endings occupy consecutive workbook rows, with no retained ending inside their numerical range |
| `national.new_only_style` | ID cells with a workbook format index absent from retained ID cells in that same file |
| `national.earlier_pair` | New endings whose normalized name and father also appear together in the first edition |
| `national.pairs_repeated_in_revision` | New endings whose name and father occur beside a retained ending in the revision |
| `national.repeated_four`, `rows_with_repeated_four`, `most_per_name_four` | Repeated final-four values, rows carrying those values and maximum multiplicity of a normalized full name with a final-four value |
| `four_digit` | Trial, group, pairs, agreements at full available width, agreements at four places, local four-place values found anywhere in the revision. Same sources uses just the source pages represented among the 15. Full valid requires a full local number passing the checksum |
| `national.lost_key_and_name` | Original rows with both an absent ending and an absent exact full name in the revision |
| `national.lost_distinct_names` | Distinct normalized full names among those rows |
| `blind` | Ending group, count of differing digit positions, frequency. Each trial selects on names alone. `minimal` is the main comparison |
| `agreement` | Wider link class, differing digit positions, matching father supplied, successful check on a full number, frequency. False for father can also mean unavailable. False for the checksum includes partial fields |
| `counties` | Counts by edition outcome. Add both, first only, revised only, unmatched and open. Add overlap to recover the original number of lines. Full, partial and short subdivide unmatched. Missing keys are zero |
| `screen` | Raw check-digit passes, including the masked subset. Of these passes, `no_six` has no six-digit hit in either edition. `neither` also has no exact full-name hit. The remaining four categories split that group |
| `failed_full_checks` | Ten-digit local fields presented as full numbers that failed the arithmetic test |
| `sensitivity` | Unmatched category, minimum full-name edit count, minimum alternate edit count, longest suffix hit of four to six digits, close combined candidate, frequency. Edit counts cap at four. No alternate is grouped with four or more edits. A zero suffix length means no hit of four or more |

## Comparison rules

The ID column in each national workbook consists of ten characters with four leading zeroes. The comparison uses the last six. For a local field, the program uses the declared or supported width. It never generates missing digits. For a full ten-digit field, multiply the first nine digits by 10 through 2 in order, sum and take the remainder modulo 11. Compare the last digit with that remainder if below two, otherwise with 11 minus the remainder. Exclude constant strings. A valid result cannot establish registration.

**Name-only selection.** For all local entries with digits, require a unique revised record matching the local full name and, where present, father. The minimal rule drops spacing and formatting marks and maps Arabic yeh and kaf to Persian forms. The literal test preserves the letters and word boundaries. The broader rule applies Unicode compatibility normalization, retains letters, and merges common variants of yeh, kaf, alef, waw and heh. The fourth test applies the broader rule without fathers. Only after selection does the program compare the endings and group them by whether they appeared in the first edition.

**Wider linkage.** Compare every local entry with every national row in each edition. An exact normalized full name with no father conflict leads the search, with preference for matching digits and father. An agreeing suffix can support a variant if normalized name similarity reaches 60 percent with no father conflict, or 55 percent with a matching father. An exact alternate spelling or word order can also support an agreeing suffix. The similarity measure is RapidFuzz’s normalized Indel similarity, twice the longest common subsequence length divided by the sum of the two lengths.

Without an agreeing suffix the program also tests an exact alternate, a longer national spelling starting with the full local form of at least eight letters, or at most two edits with similarity at least 90 percent. A conflicting father prevents automatic linkage. All affirmative links and leading negative candidates are retained. The rank values only order candidates. They do not estimate the probability of a match.

**Review.** The restricted decision table sets aside three Khomam overlaps, keeps one Shaft and one Rudbar record unresolved, selects between two first-edition rows for a Rasht entry and accepts a shorter Khomam form with a matching father in both editions. No national row is used twice within an edition. Cases labelled unmatched have neither an exact normalized full-name hit nor a hit at the local comparison width, and no accepted alternative. The two short fields use provisional six-digit endings only.

**Stress tests.** Reorder name components, remove or substitute a parenthetical alternative, test shared prefixes in either direction and look for candidates with the same father or the same final four digits. For each unlinked record test all rows for a combination of at most three full-name edits and at most one mismatch in the last four places. Dropping the one record within two name edits gives the conservative 17. A very different spelling or a mistake in more than one field can still defeat this comparison.

The local lists differ in scope and completeness. Some appear as text and others as photographed or scanned tables in local reporting. The program starts from an auditable transcription of those sources. It does not read handwriting or infer names from pixels.
