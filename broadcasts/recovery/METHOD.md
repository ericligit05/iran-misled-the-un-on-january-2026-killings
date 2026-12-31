# How the broadcasts were checked

[The interview and the sample](README.md), [The Dezful recording](DEZFUL.md), [Source table](sources.csv), and [Comparison measurements](correlation.csv).

## The interview quoted in paragraph 34

The [UN report, page 6, footnote 13](https://documents.un.org/api/symbol/access?s=A/HRC/63/61&l=en&t=pdf#page=6) cites an IRIB post on X. We could not retrieve that post’s video. The sequence of statements in the Mission’s quotation matches the Persian account in IRIB’s own 13 January broadcasts. We recovered a separate video posted by IRIB News on Telegram at 14:25:43 Tehran time that day. We cannot establish whether the X video had the same beginning, end or captions.

The 125.12-second Telegram video allowed a direct comparison of the sound across broadcasts. We divided the first 124 seconds into 62 consecutive two-second blocks. For each we found the closest point in each recording by comparing its waveform. “Position” below is the location in each recording corresponding to the start of the Telegram clip. The numbers can be checked in [correlation.csv](correlation.csv).

| Recording | Position | Median peak across 62 blocks | Result |
|---|---|---:|---|
| IRINN, 13 January at 14:00 | 25:42.74 | 0.967 | All offsets within 0.003 seconds of one another |
| Channel One at 14:00 | 25:40.51 | 0.964 | Within 0.002 seconds |
| Tehran at 18:00 | 04:09.82 | 0.893 | Within 0.004 seconds |
| IRINN archive clip, listed at 14:24:52 | 00:52.77 | 0.969 | First 60 blocks agree within 0.003 seconds. The clip ends before the full passage finishes. |
| Channel Two, 14 January at 20:30 | Four separate spans | 0.176 | Sixteen strong blocks in four groups, separated by edits |

The 14 January report matches the 13 January IRINN recording at the following approximate times. These mark sound, not the precise frame of a picture edit.

| 14 January | 13 January | Material carried over |
|---|---|---|
| 27:20.8–27:28.7 | 26:36.2–26:44.1 | Part of the description of the shotgun |
| 27:29.1–27:32.3 | 26:45.3–26:48.5 | Different types of shot |
| 27:32.5–27:44.1 | 27:03.3–27:14.9 | Hunting and severe injury |
| 27:44.1–27:53.4 | 27:26.5–27:35.8 | The claim about increased casualties |

The two longer internal cuts omit roughly 14.6 and 11.6 seconds. The next-day report is shorter throughout. The repeated versions carry one person’s statement.

## The pictures under the police introduction

From 27:16.50 through 27:20.25, the Channel Two pictures match the sequence beginning at about 26:46 in the IRINN recording. [The comparison](picture.csv) samples four pictures per second and searches the earlier broadcast from 26:25 to 27:50. Fifteen of the sixteen samples during the introduction find their closest match at the same 30.50-second shift. One sample selects a similar earlier frame. The agreement identifies reused pictures. It cannot establish the speaker’s employer or medical credentials.

[The script](picture.py) scales each frame to 96 × 54 grey values, compares the central 60 × 32 region above the news ticker and normalizes brightness and contrast. The table gives each best match and the median similarity across the entire searched interval for that sample. It contains no images. Times identify sampling bins and can differ from actual frame times by a fraction of a second.

## What was searched and heard

**We searched timed text for 3,119 programme entries across 44 television channels on 32 dates.** The count includes repeated material. We counted each catalogue identifier once even if both transcriptions were available. Two pairs of entries have the same channel and start time, one on 9 January and one on 18 January. The search uses whatever timed text survives for each entry. It does not measure hours of viewing or the number of distinct reports.

The preserved 7–13 January listing has 5,010 programme entries. The preserved speech-recognition archive has at least one timed line for 1,706 of them. We also searched files for 1,413 additional Telewebion programme identifiers dated 14 January to 21 February. Only 26 dates in that range have text. The listing includes another 1,305 short clips without these transcripts. We checked the short-clip entries by title and time, including the one spanning the 13 January interview, then retrieved and matched that recording. The nine regional channels with listings on 9 January, including Tehran, have 70 programme entries between them. Eight of those entries lack timed text. The script reports the breakdown by channel. These checks cannot determine the contents of the 3,304 programme entries without text.

Earlier work had identified the 13 January interview in connection with the weapons shown, the Telegram post in connection with a caption change and the 5 January police video in connection with statements about police arms. Matching the UN quotation exposed the earlier reference to a sample. Matching the recorded words across editions established the later police introduction and the reuse of the Dezful account.

Compare the [words and speaker changes](PASSAGES.md) with the sound in each edition. Start at 26:57 in the 13 January IRINN programme and at 27:20 in the 14 January Channel Two bulletin. The quoted recovery statement precedes the account of intent. The second programme retains the latter and introduces it as an explanation from the police.

## Reproduction

The public folder omits film and links to graphic footage or identifying records. It supplies the programmes, times and SHA-256 digests. The digests for broadcast excerpts refer to the retained local copies made by joining the original streams without re-encoding. Full broadcast dates in the source table use Tehran schedule times. For web records the digest covers the captured page. Live pages can change.

Run the first command from this directory with Python 3.10 or later. It checks the three public tables and summarizes 798 measurements for nine recording pairs. It does not need the underlying videos.

```sh
python3 -B check.py
```

With controlled access to the inputs, [find.py](find.py) checks both snapshot digests and searches the [two timed-text sets](../METHOD.md#reproduce-the-checks) separately. The `transcript_set` column identifies the 30-second windows (`fixed_30s`) or variable timestamps (`variable`). For each query, the script reports the first matching passage in each file. Its time marks the start of the matching text segment. Check the exact words and timing against the recording. Variant phrasing and transcription errors can defeat the search. A match cannot establish the truth of a speaker’s account.

```sh
python3 -B find.py all_jan7_to_13_listing.jsonl tr_text.tgz
```

With the retained source directory, verify the local copies and recompute the matches using FFmpeg and NumPy. The recordings index supplies each local path and programme offset. For each source block [compare.py](compare.py) subtracts its mean and calculates normalized cross-correlation against every position in each target excerpt at 4,000 samples per second. The police comparison uses one-second blocks to locate shorter cuts. A peak of 0.60 is a descriptive cutoff used to summarize the table. It is neither a probability nor an automatic identification rule. Check the pattern of adjacent matches and their time offsets.

```sh
python3 -B check.py --recordings ../private/sources.csv
python3 -B compare.py ../private/recordings.csv > new.csv
diff -u correlation.csv new.csv
python3 -B picture.py ../private/recordings.csv > frames.csv
diff -u picture.csv frames.csv
```
