# One interview, two translations and a death the judiciary recorded

**The date range and the denial occur in the same answer.** Al Jazeera English carries the minister’s answer in translation. His own channel and the [Iranian embassies in Niger](https://niamey.mfa.gov.ir/portal/newsview/781563) and [Senegal](https://dakar.mfa.gov.ir/portal/newsview/781720) each put the denial in writing in Persian. The embassies give the dates and the denial together in point 1 of their summaries.

| What to listen for | [Al Jazeera English, 13 January](https://www.youtube.com/watch?v=Hv_UNXMHpys) | [Al Jazeera Arabic, 12 January](https://www.youtube.com/watch?v=OSR4zwu7wPk) |
|---|---|---|
| He defines the first period as 28 December 2025 through 7 January 2026, then acknowledges some violence. | [01:18–01:40](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=78s) | [01:17–01:39](https://www.youtube.com/watch?v=OSR4zwu7wPk&t=77s) |
| He describes the police and security forces present at demonstrations as unarmed, then contrasts the absence of deaths with some injuries. | [02:21–02:38](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=141s) | [02:20–02:37](https://www.youtube.com/watch?v=OSR4zwu7wPk&t=140s) |
| “We did not fire on the demonstrators.” This separate denial comes later, in his account of armed groups. | [03:47–03:52](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=227s) | [03:46–03:50](https://www.youtube.com/watch?v=OSR4zwu7wPk&t=226s) |

The Arabic voice says «لم يكن هناك ضحايا، بل كان هناك بعض الجرحى». The word ضحايا can mean victims or casualties. The contrast with people wounded, the English word “fatalities” and the minister’s [written Persian account](https://t.me/s_a_araghchi/9696) resolve the meaning. The voice-over obscures the underlying Persian at this point. The English quotation comes from the English broadcast.

We matched all 275 seconds of the minister’s channel video to the Arabic interview, starting 41.884 seconds into the programme. The [correlation table](alignment.csv) gives the closest match for each successive block and the best alternative at least one second away. The three recordings document one interview.

## Reproduce the comparisons

Run these commands from this directory. Set `cases` to the extracted confidential directory named `investigative` and `sources` to the extracted directory named `sources`. The checks require Python 3, xlrd, lxml, NumPy, Poppler’s pdftotext and FFmpeg.

```sh
python3 -B kuhdasht.py "$cases"
python3 -B align.py "$sources/chronology/interview" > observed.csv
python3 -B gate.py "$sources/chronology/ilam/raw/gate.mp4" > observed.tsv
```

[The case check](kuhdasht.py) reads the name from the judiciary’s account, compares the father’s name and birth information across two provincial sources and checks both national spreadsheets and the revised PDF. It tests the alternative given name printed by Tasnim. Only the row and page locators are printed. The confidential case folder gives the source passages.

[The sound comparison](align.py) takes up to the first seven minutes of each programme and matches successive ten-second blocks of mono sound at 8 kHz. Small differences in decoding can affect the last decimal places. Compare the offsets and the correlations in the [reference results](alignment.csv).

[The picture comparison](gate.py) measures the apparent width of the gate panel relative to fixed features in a short film published by the Kurdistan Human Rights Network. Compare [frames 0 and 105](gatecheck.tsv). In 3½ seconds of playback the panel narrowed from 584 to 531 pixels. The distance from a guardhouse window to the right post changed from 987 to 983 pixels. This supports movement at the gate. The [two recordings](recordings.md) do not establish when the first shot was fired.

[The first eleven days](README.md)
