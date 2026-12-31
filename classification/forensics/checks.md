# How much difference could late entries make?

The [annual comparison](README.md) allows all 991 deaths to fall within the unrest. The same table lists 249 deaths for spring 1404, which ended six months before the protests began. What if the table included those deaths and the service recorded some January cases late?

| Test | Maximum available to explain the 1,100 | Still to explain |
|---|---:|---:|
| Count the entire reported year | 991 | 109 |
| Remove only the 249 deaths in spring 1404, before the unrest | 742 | 358 |
| Then allow all 299 deaths in spring 1405, after the reporting year | 1,041 | 59 |

The second and third calculations assume that the 249 are included in the annual 991. The first uses no quarterly figures. None assumes that the printed winter number is right.

Read the middle group of columns in the upper panel of [page 84, table 5-10](https://amar.org.ir/Portals/0/Articles/ghozaresh.farhangi.01.1405.pdf#page=84). The first spring row marked بهار ۱۴۰۴ gives 217 men and 32 women. The last row, بهار ۱۴۰۵, gives 262 men and 37 women. The earlier [summer report, page 85](https://amar.org.ir/Portals/0/Articles/ghozaresh.ejtemaei.0204.pdf#page=85), and [autumn report, page 84](https://amar.org.ir/Portals/0/Articles/ghozaresh.ejtemaei.03.04.pdf#page=84), both give 249 for that first spring. Both give 261 for summer, where the later table prints 249. This is why the calculation sets aside the disputed summer and winter rows.

These tests allow every death in the remaining periods to belong to the unrest. Other deaths during those periods would leave less room. A different definition, a separate register or delays beyond spring 1405 could still reconcile the two figures.

## Why we use the annual figure

Two other columns in the same table can be checked against separate publications by Legal Medicine. The annual totals and both sex breakdowns agree. The seasonal figures do not.

| Entry | Check against the original agency’s account |
|---|---|
| [Road deaths, 13 June](https://www.mizanonline.ir/fa/news/4902663/) | Both give 19,540 for the year. Subtracting the reported Dey and Esfand counts of 1,170 and 1,560 from the table’s winter total of 5,104 leaves 2,374 in Bahman. Legal Medicine put the highest month all year at 2,062. |
| [Drownings, 21 July](https://www.mizanonline.ir/fa/news/4909167/) | Both give 888 for the year. Legal Medicine explicitly assigns 363 to Tir, Mordad and Shahrivar, the summer months. Earlier tables put 363 drownings beside 261 cold-weapon deaths in summer. The later table puts both figures in autumn. |

The annual total also needs a direct check. For example, [Legal Medicine reported 831 carbon monoxide deaths in May](https://www.mizanonline.ir/fa/news/4897714/), while the later table gives 830 for the same year. The evidence supports asking for the return behind 991. It supplies no replacement figure for that year or for January.

## What did Legal Medicine mean by “cold weapons”?

In a [study of deaths in 1380–89 published by the judiciary](https://www.mizanonline.ir/fa/news/2778/), Legal Medicine counted deaths from injuries caused by knives, large blades and daggers, including deaths from complications. See part A, items 10 and 11. It listed firearms separately and treated manner of death in part B. The examples overlap with Azizi’s. The instructions for 1404 would show how the service treated cases with several injuries in January.

## What officials said they checked

In the [state broadcaster’s interview on 21 January](https://www.iribnews.ir/fa/news/5693191/), the State Security Council secretary explained why officials waited to announce a toll. He said they had reviewed «علت فوت این‌ها چه بوده؟ از کدام گروه بودند؟» — “What was their cause of death? Which group did they belong to?” See his first answer on the delay. When the interviewer later asked about the roughly 600 to 700 outside the 2,427, he said some could be ordinary people still under review. Officials described a review by cause and group. That makes it reasonable to ask for the two together. It does not establish that they had settled every case.

## Why the other numbers cannot supply the missing breakdown

- The [defence minister’s remarks on 15 January](https://www.imna.ir/news/940759) mention knives, suffocation and «نزدیک به ۶۰ درصد» (“close to 60%”) in connection with blows to the head. The paragraph beginning «وزیر دفاع با اشاره به سایر ابعاد» gives no total. A head injury can overlap with a weapon category. Adding percentages would risk counting people twice.
- In the [21 January interview](https://www.iribnews.ir/fa/news/5693191/), the question immediately before the head of Legal Medicine said «آمار جزء نداریم» (“we don’t have a breakdown”) concerned women and children. The interviewer later asked the State Security Council secretary about women and children by weapon. He answered «الان نه» (“not at the moment”) and said Legal Medicine would supply the information to the relevant authorities if necessary. Earlier, the agency’s chief had put deaths from burns at 15. Did the authorities request a breakdown by age and weapon before answering the Committee on the Rights of the Child?

The shortest route to a check is the original tabulation behind the 1,100 and its instructions for assigning a cause of death. A count of people injured by a weapon could be larger than the number whose deaths were recorded under that weapon.

## Reproduce the table from the original PDFs

[Published sources and digests](sources.csv), [Annual counts](annual.csv), and [Extraction script](check.py).

The Statistical Centre’s PDF links can time out. The three indexed editions and their catalogue pages are preserved together. Use the filenames in the table below. Keep the PDFs unchanged.

| Statistical Centre catalogue | Local file | Table 5-10 |
|---|---|---|
| [Summer 1404](https://amar.org.ir/statistical-information/statid/57091) | `summer1404.pdf` | 85 |
| [Autumn 1404](https://amar.org.ir/statistical-information/statid/57162) | `autumn1404.pdf` | 84 |
| [Spring 1405](https://amar.org.ir/statistical-information/statid/58308) | `spring1405.pdf` | 84–86 |

Run `python3 check.py --sources .` with the script, the CSV and the three PDFs in one directory. This requires Poppler’s pdftotext. The script checks the file digests, reads the annual and seasonal rows, compares all 15 cause totals and the 14 available sex breakdowns, and repeats the arithmetic above. Without the PDFs, `python3 check.py` checks just the transcribed data and arithmetic.
