# How to check the sources

[Source table](sources.csv), [Field command](README.md), and [Recordings](recordings.md).

The table identifies the retained source files by its publisher, page or download link, an optional recording link, byte size and SHA-256 digest. Save the specific media and PDFs under the filenames in the table to reproduce the checks. A digest identifies the exact copy examined. Web pages can change and a player may deliver another encoding of the same speech. Compare dates, visible content and quotations as well. The original Fars page cited by Amnesty and the Kayhan London article have no readable local copy in the table. The corresponding evidence comes from Mashregh and Kayhan London’s own post and images. The digests cannot verify the events described by a speaker or authenticate the photographed minutes.

## Names in the report

Use the [English UN PDF](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf) with Python 3 and Poppler’s pdftotext. The [script](check_report.py) requires the examined digest and checks for 47 nonempty pages, the page 12 quotations and occurrences of “police” and “Basij” as positive controls.

```sh
python3 check_report.py A_80_717--S_2026_363-EN.pdf
```

The extracted text contains zero matches for Guard or Guards as standalone words, IRGC with optional spacing or periods, Pasdaran or Sepah. There are nine occurrences of police, including one on page 12. The three Basij results all contain “120 Basij centres.” This tests the English text layer. It does not search photographs, other language editions or every description that could encompass a force. The [Mission’s separate report](https://documents.un.org/api/symbol/access?s=A/HRC/63/61&l=en&t=pdf) fails the file check as expected.

## Matching editions of a speech

The [alignment script](align.py) uses FFmpeg and NumPy and writes numbers only. For each selected seven-second window in the **second** file it searches the whole first file for the closest pattern of changes in sound level. It filters below 280 Hz, decodes mono audio at 4 kHz and sums absolute sample amplitudes every 20 milliseconds. The comparison uses Pearson correlation of log amplitudes. The offset is the matching time in the first file minus the start time in the second, in seconds. The coefficients measure similarity and cannot be used as probabilities.

```sh
python3 align.py majlis.mp3 jan19_0.mp4
python3 align.py majlis.mp3 november.mp4
python3 align.py novsnn3.mp4 novtasnim3.mp4 --starts 64 78 92 99 106 120 141
python3 align.py novtasnim3.mp4 november.mp4 --starts 64 78 92 99 106 120 141
```

| Comparison | Window starts in second file (s) | Offsets (s) | Correlation range |
|---|---|---|---|
| Parliament and Iran Press | 1, 9, 17 | +256.12 throughout | 0.9597–0.9701 |
| Different address by the same speaker, January versus November | 1, 9, 17 | +25.00, −7.02, −9.64 | 0.4428–0.5886 |
| SNN and Tasnim in November, before the restart | 64, 78, 92, 99 | −55.04 to −55.02 | 0.8603–0.8914 |
| Same recordings, after the restart | 106, 120, 141 | −53.44 to −53.42 | 0.8611–0.9079 |
| Direct Tasnim file and Aparat copy | All seven November windows | −0.04 throughout | 0.9816–0.9906 |

In January, the constant offset puts the excerpt at approximately 04:16–04:42 of the office recording. The same procedure on a different speech returns inconsistent offsets. In November, the approximately 1.6-second shift between the publishers coincides with a change of camera view in Tasnim at about 01:45.5. Listening to the corresponding words identifies a false start in SNN. The two Tasnim copies track each other through the transition.

The numerical checks locate shared passages. They cannot identify a speaker or recover a syllable. Independent listening passes on the Persian passages informed the [recording notes](recordings.md). The source context included the complete published text of the January address and its audio from 02:30 to 05:20, the entire Iran Press extract, the November Aparat copy, SNN’s November third video, Tasnim’s corresponding passage and SNN’s December clips 4–6. The November and December extracts do not provide uninterrupted coverage of the events.

Tested with Python 3.12, NumPy 2.6, FFmpeg 9.0 and Poppler 26.11. Small offsets can vary with the decoder. An out-of-range request such as `python3 align.py majlis.mp3 jan19_0.mp4 --starts 24` fails because a seven-second window will not fit.
