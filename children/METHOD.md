# How the names and ages were compared

## The two records behind the comparison

The President’s Office workbook dated 3 February 2026 has columns for sequence number, given name, family name, father’s name and the last six digits of the national identification number. The initial workbook circulated by ISNA on 1 February omits the sequence column. Read worksheet 1, rows 2–3,039 and 2–2,986 respectively, counting the header as row 1. The announcements and data rows are counted separately. First notice (Office of the President, 163429). [Revision notice](https://president.ir/fa/163442)

Iran Human Rights (IHRNGO), *Crisis of Children’s Right to Life*, World Children’s Day 2026, Persian edition, PDF pp. 19–25, entries 1–281, supplies the available names, ages, provinces and dates. The last six entries give incomplete or unknown names. All six fall among the 121 entries without an exact match in the revision. The English edition, p. 15, figure 2, notes five children whose precise ages were unknown. The language editions list people in different orders. The comparison uses Persian throughout.

We found the Persian child table after an earlier comparison relied partly on English transliterations and combined editions. It permits a direct check against the revised workbook alone.

## One child-list entry, one comparison

Join each state given name and family name. Apply Unicode NFKC, remove format controls, map Arabic yeh and kaf to their Persian forms, standardise digits and remove whitespace on both sides. Retain letters, titles, punctuation and parenthetical names. Each child-list key is distinct. Count a match only if the entire key appears in exactly one workbook row. Do this separately for each edition. One repeated name in the revision remains unresolved. A missing match can result from a spelling or naming difference.

No age comes from a name, school attendance, an identification number or a place in the workbook. The father and six-digit ending check continuity between editions only. Repeated endings cannot identify a person.

In our initial check of six collections, twelve of the 18 names flagged for a possible age of 18 or over depend solely on the Iran Victims compilation. Without it six remain. For four of those twelve, the linked profiles we could read gave ages below 18. The compilation can combine information from several sources. These discrepancies call for checking dates of birth against the civil register.

| Change one matching rule | Names with a single hit in the revision |
|---|---:|
| Require the same word breaks after normalising spaces | 116 |
| Remove spaces throughout | 159 |
| Also omit parenthetical text when a name remains | 167 |
| Also merge four spelling variants | 169 |

IHRNGO describes parenthetical familiar names in *The January 2026 Protest Killings in Iran*, September 2026, English edition, printed pp. 8–9. The eight extra matches are a separate result. The last test also merges آ and أ with ا, ئ with ی and ؤ with و. The earlier estimate of 169 used different evidence. The identical totals are coincidental.

As a check on mistaken matches we recombined every pair of given and family names from the 159 corresponding state rows. Excluding combinations that reproduce either input leaves 24,680 ordered swaps. Of these, 407 give a single hit among all 3,038 rows. A swap may create a real name. The test shows why a single hit needs scrutiny. It does not estimate the error rate.

## Checking other records

For each of the 159 full names we searched the following editions for matching records. A repeated record in one collection never creates an extra person. A numerical age below 18 or an explicit child classification qualifies as support. Unknown ages supply neither support nor contradiction. Any age of 18 or more under the same full name triggers review, even where a different person may explain it.

| Collection | Coverage and use |
|---|---|
| IHRNGO September report | Persian PDF, pp. 69–161 and 163–170. All 3,895 entries in Annex 1 and 324 in Annex 2. Check alternative ages and identities. Never count this as another organisation. The English edition, printed p. 59, distinguishes verified identities from incomplete or single-source cases. |
| Human Rights Activists in Iran, HRANA, *The Crimson Winter* | Persian PDF, pp. 177–216, all 236 child entries. Use only the 230 marked confirmed. All 82 matching entries have that status. Search pp. 217–668 for possible namesakes. General listings without ages supply no adult age. The Persian heading on p. 177 says birth after Dey 1386. The English line on p. 157 reverses the direction. We use the published child category and infer no birthday. |
| BBC Persian | 310 cards, using the explicit age where present. |
| Iran Victims | 5,537 records with Persian names, marked killed, dated 28 December 2025 through 28 February 2026 or undated. This compilation can repeat other reporting. |
| Roshangari | Reprint of material from the teachers’ coordinating council. The parser extracts 87 numbered entries with a usable name and one explicit age in years. Pupil status alone does not count. |
| Iran International | 140 age-bearing entries parsed from a saved memorial page. This is a partial check. |

The four web collections are snapshots held on 25 December 2026 UTC. Extraction can miss alternative spellings, prose mentions and records outside the snapshots. The script checks the input fingerprints before comparison.

Of the 159 names, 112 have an additional under-18 record outside IHRNGO. Eighteen of the 159 have a same-name adult age, including nine of those 112. That leaves **103 with additional under-18 support and no adult age in this exact-name check**. The one IHRNGO entry without a precise age is among the 18 flagged. The [separate municipal comparison](municipal/README.md) identifies two conflicting ages, one outside the initial 18. The counts here refer only to the six collections above.

## Which records warrant the closest comparison?

HRANA and IHRNGO agree on province for 73 of their 82 common names, on day for 52 and on both for 49. Missing dates do not qualify. None of the 49 has an adult age under the same full name in the screened tables.

We then require a single row in each workbook with a consistent father and ending, a numerical age, a matching September Annex 1 entry with the same age, province and day, no Annex 2 match, no conflicting known province in the HRANA general table and no competing known date in Iran Victims. Two of the 49 fail the edition test and six have different dates in Iran Victims. This leaves 41.

A final search compares these 41 against other names in the revision and records with adult ages. For this test only, also treat two common PDF and spelling differences as equivalent, ة and ه, and لا and ال. Flag a different full name if these broader rules make it identical, if one string starts with the other for at least seven letters, or if both are at least eight letters long, share the first three and differ by a single insertion, deletion or substitution. Hold four for review.

**Thirty-seven records remain.** For 25, at least one of the four web collections supplies an age in the fields we compared and every such field agrees with IHRNGO. In two Iran Victims records, the age field and the note disagree. One gives 17 in the field and 16 in the note. The other reverses those ages. Both ages are under 18. The comparison identifies records for civil verification. It cannot establish an exact age or a minimum death toll.

The comparison supersedes the earlier “more than 120” and 139 formulations. Of the earlier 139 candidates, 125 enter the 159 directly. Seven more require setting aside a parenthetical name, one requires further spelling changes, four rely on other linkages and two appear only in the first workbook. The earlier calculation did not establish a lower bound.

[Finding](README.md) and [Run the checks](RUN.md).
