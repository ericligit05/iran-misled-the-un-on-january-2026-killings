# Checking ages in one municipal register

[Results](README.md), [Aggregate data](aggregate.json), [Program](check.py), and [Tests](test_check.py).

## Source records

We used the presidency’s [1 February](https://president.ir/fa/163429) and [3 February](https://president.ir/fa/163442) announcements to identify the two editions. The first announcement now links to the revision. Use the [archived first edition](../../register/SOURCES.md) for the original rows. There are 2,985 and 3,038 rows below their headers. The headings give the last six digits of a national identification number. We used these digits only to compare the national files. The city’s public records supply no corresponding number.

The Cemeteries Organization of Isfahan Municipality operates the Bagh-e Rezvan register. The saved extract contains 32,200 distinct entries on 161 pages of 200 rows. The service reported 211,505 results. Two pages are missing near the older end of the extract. Uniqueness applies to the saved records. We cannot claim complete coverage of the city.

The original collection did not verify the server certificate. A second review checked eight pages over verified HTTPS on 30 December 2026. The saved objects reproduce all eight later page digests, including every entry dated 8–10 January and every case used for the child and new-number comparisons. The second read tests the accuracy of the copy. It cannot confirm what paperwork the city used.

## How we matched the records

1. Select entries whose death field falls in January 2026. The municipal extract contains 954, including 328 dated 8–10 January. Count ages before comparing names. Of the 328, 12 have dates indicating an age under 18. The program reports that count as `focus_U18_before_matching` and the ten matches as `focus_U18`. Keep the given name, surname and father’s name in separate fields. Ignore spacing and formatting marks and standardise Arabic and Persian letter forms. Exclude empty fields and any full name repeated anywhere in the extract or revised file.
2. The three fields agree in 223 January comparisons. Calculate completed years by subtracting the birth year from the death year and subtracting one if the birthday had yet to occur. Use the Solar Hijri calendar. Missing dates and an unvalidated leap day cannot establish age. A separate check converted the selected dates to Gregorian dates and gave the same ages.
3. Of 13 January matches with dates giving an age under 18, eleven match all three unedited fields. The remaining two differ only in spacing in the father’s name. Twelve stay below 18 even if only the birth year is used. Twelve have unchanged names, fathers and six-digit endings in both national files. The remaining full name and ending are absent from the first file.
4. Separately, examine all 97 endings that appear only in the revision. Seven attached names meet the municipal rule. All seven have death dates in the three-day interval. Each full name is absent from the first file. These matches support investigating the underlying deaths separately from the accuracy of the displayed numbers.
5. Compare with the Persian table on pages 19–25 of Iran Human Rights’ November report, using full name alone. It supplies no father’s name. Two of the 13 have no exact match. One is part of a longer name already examined. A date discrepancy can reflect a different person, different dates assigned to the same death or an error. We do not infer that the municipal date is necessarily correct.
6. For the ministry question, retain leading zeros and count repeated four-digit endings in the revision. Of 2,608 distinct endings, 394 occur more than once. The comparisons remain inconclusive about what the ministry actually did.

## What remains confidential

The two January reports attach the word for pupil directly to the full name. They give neither a birth date nor a father’s name. A reported family visit does not prove a formal award or school enrolment. Only the municipality supplies the dates used in the calculation. The civil death registration, birth record and school return would test the connection. Names, case-specific links, exact dates and row references are withheld here.

## Offline reproduction

The program needs Python 3.10 or later, xlrd 2.0.2 and Poppler’s pdftotext. It checks the input digests and writes only totals to standard output. The first input is the folder of preserved municipal pages. The remaining inputs are the two national spreadsheets, November Persian child report and the municipal repeat-check log. The private source register identifies the copies. The tests use invented entries and require no evidence files.

```
python3 -B -m unittest discover -s . -p 'test*.py'
python3 -B check.py isf200 first.xls revised.xls cfa.pdf reread.json
```
