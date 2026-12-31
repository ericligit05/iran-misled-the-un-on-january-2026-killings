# How to check the recordings

[The main finding](README.md), [Source register](sources.csv), [Dezful sources](dezful-sources.csv), and [Caption samples](early.csv).

## Sources, timing and access

The register identifies controlled recordings by network, date, listed start, elapsed position and SHA-256 digest. For broadcast excerpts the digest belongs to the saved file. The short strips in [the picture comparison](SCREEN.md) contain no faces. Full programmes, identifying material and sensitive source links are kept separately. The links in the register cover the text sources suitable for direct reference. Article numbers identify two other reports.

We recovered 17 excerpts from 13 Telewebion programmes. We saved the programme details and playlists, selected the segments overlapping each requested interval and copied the sound and picture streams into MP4 without re-encoding. The 278 input segments are individually indexed with addresses, time ranges and digests. The original transport segments around the paper reading from 124:00 through 125:30 are retained alongside the MP4, as are seven input segments for the Channel Two sign-off and five for the regional comparison. Earlier archived excerpts provide comparison material. A separate sample of Channel Three's 15:41 programme covers 23 positions with four original transport segments retained, including the entire early caption passage.

[The programme records](programmes.csv) provide two further checks. The service gives both school programmes the same series identifier. Its record for 9 January links directly to the 10 January broadcast as the next episode. The title of the 13 January replay names a guest whose name appears beside the national police chief’s title in the opening paragraph of the 13 January press account. [The code](programmes.py) checks this without printing the name. The year in the current generic series label for Channel Two’s 20:30 news differs from the individual episode date. We used the episode’s own date, 20 Dey 1404, and its listed start on 10 January 2026.

The elapsed position equals the time of the first selected segment in the playlist plus the position in the excerpt. All 17 audio tracks begin at file zero and run within 0.017 seconds of their playlist lengths. The first decodable picture can be later. The largest gap is 1.51 seconds at the start of the paper excerpt, well before the reading. Picture timestamps refer to the common file clock. Treat the listed start as local broadcast time. Although the service returns a trailing Z, the listed hour and minute agree with the Tehran clocks in the pictures. For example, 13:41 plus 13:22 gives 13:54:22, and the clock says 13:54. The Isfahan clock reads 17:15:16 where the listing plus elapsed time gives 17:15:28. We give priority to the visible clock. Times derived from listings alone are approximate. The two edited Telegram posts use actual UTC timestamps, to which we added three hours and thirty minutes.

## What came from earlier work

Prior research had identified the paper and both phone readings, the Channel One parallel, the remarks on Channels Two and Three, the account of masked gunmen, and the chief’s references to a tougher response. The comparison here recovers the notice readings from the broadcaster, checks the visible attributions and their times, examines the chief’s statement about targeting a shooter and tests reuse against other transmissions. It also links the previously observed provincial warning to two education-channel banners. The original research had recorded an invitation to mosques in an earlier spoken appeal and a later caption at about 16:28. The new Channel Three frames put the caption on air by about 15:58.

In the [school broadcasts](NOTICES.md), compare the shorter name of the council in the first reference with the full name in the presenter’s later guess. The earlier Channel One address ends mid-sentence in the sample. The available portion lacks the sentence about the police’s inability to distinguish people in the crowd.

For the police interview, distinguish the chronology proposed by the interviewer from the chief’s own description of targeting and weapon use. In the news bulletins, the speaker may be reading one authority’s statement while the caption identifies another. The [Dezful comparison](DOCUMENTATION.md) matches two early copies of the account to the evening broadcasts. Times and translations are approximate. The [transcription method](../METHOD.md) and [source index](sources.csv) identify the recordings and the means of locating each passage.

## Does the same recording survive?

[compare.py](compare.py) first checks each recording against the corresponding public digest. It decodes one mono channel at 4,000 samples per second. For each successive non-overlapping two-second block in the source, it calculates the highest mean-centred, normalized correlation anywhere in the target. The [407 rows](measurements.csv) include weak matches and parts that lie outside the common interval. A peak of 0.60 is a screening threshold. Repeated high scores at a consistent displacement provide the evidence of reuse. These scores are not estimates of the probability that a quotation is correct.

| Pair | Blocks at or above 0.60 | What to check |
|---|---:|---|
| Earlier paper excerpt and recovered 9 January programme | 78 of 92 | From 123:31 through 126:07 by the earlier nominal base, all 78 blocks place the recovered recording 0.819 seconds earlier. Timing here follows the recovered stream. |
| Chief, 12 January, and Channel One replay, 13 January | 154 of 170 | All consecutive blocks from 11:08 through 16:16 fall 3.820–3.824 seconds later in the replay. Median correlation 0.952. |
| Channel Two report and 14 January Hamoon 20:00 edition | 58 of 65 | From 24:18 through 25:52, 47 blocks lie 496.245 seconds earlier. The next 11 lie 495.644 seconds earlier. The shift changes after the passage in question. Its cause is unknown. |
| First and second readings on 10 January | 0 of 80 | The highest peak anywhere is 0.301. Together with the different introductions, this weighs against an identical soundtrack being played twice. |

The [separate Dezful table](dezful.csv) uses one-second blocks. Compare source seconds 27–30 and 38–41 in the Mehr file. Across those groups the displacement to the other early recording is stable. In each of three television versions it shortens by about 6.70 seconds, with weak matches in between. Other passages were also shortened.

## Did the pictures change under the same narration?

[The picture test](pictures.py) compares one image per second on Channel Two against ten per second across the entire Hamoon excerpt. It uses the middle 60% of the width and half of the height, starting 23% below the top, to reduce the effect of the channel logos and captions. Each crop becomes a 48 by 30 array of grey levels. The score is a mean-centred, normalized correlation.

The [116 measurements](pictures.csv) include the best match anywhere, the best within three samples of the displacement predicted by sound, and the best in the unrelated opening of the 9 January IRINN bulletin. From 25:16 to just before 25:37, **all 21** best matches lie in the predicted window. The median correlation is 0.986. Eighteen exceed 0.85 and none of the comparison frames reaches 0.547. The lowest of the 21 is 0.569 at 25:32. This supports reuse of a sequence of pictures along with the narration. It cannot tell us whether the pictures depict the acts being described, whether the original sounds belong to them, or whether one version was taken directly from the other.

The visual timing also shifts by about six tenths of a second between 25:50 and 25:51. The recorded displacement for the two-second sound block beginning at 25:50 reflects the best overall match for that block. The smaller shift in duration supplies no evidence of a change in the sequence about shootings, which ends earlier.

## How the texts were tested

[phrases.py](phrases.py) reads exact, one-based ranges among nonempty text nodes of the archived articles, excluding scripts and a related-stories panel. It harmonizes letter forms and references to twelve, then removes spacing and punctuation. Each cell in [phrases.csv](phrases.csv) records whether the sequence occurs at least once in the specified extract. Several rows cover the same institutional message. A zero cannot exclude a paraphrase, another edition or an unpublished order.

[search.py](search.py) repeats the Persian searches for instructions, questions about separating people, watching from curiosity, variants of the paper, targeting a shooter and the edited report. The [screening totals](search.csv) cover 3,134 files with 30-second windows (`fixed_30s`), 1,940 with variable timestamps (`variable`) and 48 with timed lines in the three additional directories (`other`). The first two labels follow the [archive directory order](../METHOD.md#reproduce-the-checks). The script checks the archive digest before scanning it.

This search counts files with timed lines, including 68 in each archive set without a Telewebion episode suffix. The same programme can have several transcripts. The 669 candidate windows include repeats and irrelevant passages. They do not measure the number of programmes, incidents or warnings. Coverage is incomplete.

## Reproduce the checks

From this directory, run the first command with Python 3.10 or later. It checks file digests, relative links and the reported figures. The other commands require access to the controlled files, FFmpeg, NumPy or lxml as applicable. Replace the directory arguments with the supplied locations. The earlier comparison uses its own index. The last command also takes three directories of additional transcripts in the order shown.

```sh
python3 -B check.py
python3 -B programmes.py CONTROLLED > programmes-check.csv
python3 -B compare.py CONTROLLED/recordings.csv > measurements-check.csv
python3 -B compare.py --dezful EARLIER/recordings.csv > dezful-check.csv
python3 -B pictures.py CONTROLLED/recordings.csv > pictures-check.csv
python3 -B frames.py CONTROLLED/recordings.csv recovered-frames
python3 -B captions.py CONTROLLED recovered-frames
python3 -B phrases.py CONTROLLED/sources.csv > phrases-check.csv
python3 -B search.py tr_text.tgz radio/tr radio/trf television/transcripts > search-check.csv
```

Compare rebuilt measurements to the published tables, allowing for rounding and decoder differences. The scripts for the pictures use the recorded file offsets. The number after the hyphen in each early caption filename is the one-based segment number in the playlist. The sample comes from four seconds into that segment.
