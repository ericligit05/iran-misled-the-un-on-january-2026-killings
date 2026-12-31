# Comparing the broadcasts

The comparison concerns what IRIB reported in selected passages. Telewebion supplies the video and programme records. The [four town rows](towns.csv), [dated written sources](sources.csv), [catalogue counts](catalogue.csv), [search results](matches.csv), [recordings](captures.csv), [segment checksums](segments.csv), [frame times](frames.csv) and [soundtrack comparisons](alignment.csv) let readers check separate parts of the finding.

## What the search covered

| Snapshot for 7–13 January 2026 | All channels represented | Razavi Khorasan |
|---|---:|---:|
| Distinct programme entries | 5,010 | 97 |
| Separately listed clips | 1,305 | 0 |
| Programmes in both timed-text sets | 1,273 | 52 |
| Variable timestamps only | 3 | 0 |
| 30-second windows only | 430 | 7 |
| **Entries with some timed text** | **1,706** | **59** |

The listing holds 6,315 distinct episode identifiers across 55 channel descriptors. It includes entertainment and sports. The counts describe what two preserved snapshots contain. A programme qualifies for the text count with one nonempty time-coded line. A repeat broadcast counts as another entry. Two IRINN2 entries share a title and a start time of 12:16:57 on 9 January. The 1,706 entries represent 1,705 distinct combinations of channel and start time. The figures say nothing about unique hours or complete listening coverage. No clips contributed text in this comparison.

The source listing used Telewebion’s channel and date endpoints for 7–13 January, requesting programme and clip results separately in pages of 300. The [channel list](https://gateway.telewebion.ir/kandoo/channel/getChannelsList/?NumOfItems=500&v=3.4.8) and an [example day](https://gateway.telewebion.ir/kandoo/channel/getChannelEpisodesByDate/?ChannelDescriptor=khorasanrazavi&FromDate=2026-01-10T00:00:00&ToDate=2026-01-10T23:59:59&IsClip=false&First=300&Offset=0) show the query structure. The original collection code could turn an unsuccessful query into an empty result. A gap in this listing cannot establish that nothing aired or that material was deleted.

Speech recognition produced two sets of Persian text from 16 kHz mono recordings. One used 30-second windows and skipped windows with low signal energy. The other used voice activity detection and a beam size of one, producing variable timestamps. A timestamp can mark the start of a window several seconds before the words of interest. Two transcripts of the same recording count as one source.

The search required Neyshabur, Chenaran and Shandiz in one 10 January Razavi Khorasan transcript. Nine of 15 listed programmes for the day had timed text. The two returns are the bulletins compared here. One [other programme](https://telewebion.ir/episode/0x16b64635) has a listed start between the two, at 15:12:56. A separate search for each town, including Torbat-e Jam, found none of the four names in either of its transcripts. The listing is incomplete and speech recognition can miss place names. The search cannot establish what information reached the newsroom between editions.

For 9–10 January, the national query looked in IRINN and Channels One, Two and Three for سبز قبا followed within 300 characters by چندین شهید and a report of several people or dozens killed. The [script](catalogue.py) gives the normalization and spelling variants. A match in either set qualifies the programme for comparison. These targeted queries reproduce the selections from known wording. They can miss paraphrases, transcription errors and untranscribed programmes.

## Checking speech against the recordings

The timed text located candidate passages. The comparison used the sound and the captions separately for the four town counts and the phrase “a fourth person” in the Shandiz report. The [Persian excerpts, translations and time codes](PASSAGES.md) mark changes of speaker and distinguish the governor’s account from the narration. Automated translation assisted the comparison. Both transcription and translation can introduce errors. Where a word changes the finding, check the recording at the indicated time.

## How the national reports were matched

The reference minutes are Channel One [37:18–38:18](https://telewebion.ir/episode/0x16b63920) in the afternoon and [36:04–37:04](https://telewebion.ir/episode/0x16b63cb3) in the evening. For each candidate [align.py](align.py) decodes mono audio at 4 kHz, divides each reference minute into fifteen consecutive four-second blocks and finds the highest normalized waveform correlation for each block anywhere in the candidate excerpt. [check.py](check.py) compares the medians and reports the range of time offsets. An alignment score measures signal similarity. It cannot decide what a word means.

Seven programme entries carried the afternoon passage and five the evening passage, including the two references. For the ten other recordings the closer reference gave median peaks of 0.8943–0.9676, against 0.0984–0.1428 for the other reference. Within each closer match the offsets span less than 0.11 seconds. The 10 January Channel Three copy has a roughly 0.10-second step during the excerpt. The two reference minutes themselves share some sound and images, with different narration.

| Listed start in Tehran | Channel | Passage begins at approximately | Closer version |
|---|---|---|---|
| 9 Jan 14:00 | IRINN | [37:25](https://telewebion.ir/episode/0x16b6391c) | Afternoon |
| 9 Jan 14:00 | One | [37:18](https://telewebion.ir/episode/0x16b63920) | Afternoon reference |
| 9 Jan 15:01 | IRINN | [56:38](https://telewebion.ir/episode/0x16b63983) | Afternoon |
| 9 Jan 17:50 | Three | [11:54](https://telewebion.ir/episode/0x16b63bfa) | Afternoon |
| 9 Jan 17:56 | One | [19:56](https://telewebion.ir/episode/0x16b63b46) | Afternoon |
| 9 Jan 20:29:59 | Two | [15:59](https://telewebion.ir/episode/0x16b63c7f) | Evening |
| 9 Jan 21:00 | IRINN | [36:07](https://telewebion.ir/episode/0x16b63cae) | Evening |
| 9 Jan 21:00 | One | [36:04](https://telewebion.ir/episode/0x16b63cb3) | Evening reference |
| 9 Jan 22:21 | Three | [40:35](https://telewebion.ir/episode/0x16b63db2) | Afternoon |
| 9 Jan 23:00 | IRINN | [14:38](https://telewebion.ir/episode/0x16b63d6f) | Evening |
| 10 Jan 00:00 | IRINN | [17:13](https://telewebion.ir/episode/0x16b63dfa) | Evening |
| 10 Jan 14:09 | Three | [07:43](https://telewebion.ir/episode/0x16b64591) | Afternoon |

These offsets mark the start of the matched minutes within each report. The schedule times preserve the clock values in the catalogue. Although the episode detail feed appends Z to its start fields, the two Channel One frames show Tehran at 14:38 and 21:36, consistent with the listed clock values plus the programme offsets. The separate creation fields in the [capture record](captures.csv) are reproduced as supplied. They do not date events in the footage.

## Prior work

[GDELT and the Internet Archive](https://blog.gdeltproject.org/visual-explorer-automatic-transcription-translation-of-irans-irinn-now-live/) described automated transcription and translation of IRINN on 6 February 2023. [Zelkaa](https://zelkaa.com/fa/sources/radio-tv-monitoring/) advertises news summaries and monitoring of provincial channels, explicitly including Razavi Khorasan. Its description does not establish which January reports it retained. [Associated Press](https://www.clickorlando.com/news/world/2026/01/10/protests-in-iran-near-the-2-week-mark-as-authorities-intensify-crackdown-on-demonstrators/) reported the broadcaster’s increasing use of “terrorists” during the January protests. Earlier work in this investigation identified the paired programmes and the printed account. Here the four death clauses can be checked against each edition, and the dates and sequence of the two national versions can be tested independently.

## Reproduce the checks

Use Python 3.10 or later from this directory. The first command uses the standard library and [checksums](evidence.sha256). It verifies file digests and the four recorded figures, totals the aggregate counts and recomputes medians from the stored blocks. It does not transcribe audio.

```sh
python3 -B check.py
```

To check the underlying search, supply the preserved JSON Lines listing and the gzip-compressed transcript tar archive. The script checks their SHA-256 values before reading them and compares the regenerated tables to the two published CSVs. The full archive contains material about identifiable people and is excluded from this public directory.

```sh
python3 -B catalogue.py --inputs all_jan7_to_13_listing.jsonl tr_text.tgz
```

The listing supplies episode ID, composite filename, channel, start and clip flag in fields `eid`, `id`, `ch`, `start` and `clip`. Under `trx/`, the two directories in lexical order contain the 30-second windows (`fixed_30s`) and variable timestamps (`variable`). The catalogue columns ending in `_only` count programmes present in just that set. The archive digest fixes this mapping.

The recount reads UTF-8 files named for the composite ID with a `.txt` suffix. It counts nonempty lines beginning with `[mm:ss]` and ignores filesystem sidecars, other runs, Internet Archive identifiers and historical completion flags. It reproduces the searches from the saved text without transcribing the recordings again.

For video, [recover.py](recover.py) checks each stored HLS segment, then joins the original streams without re-encoding. With FFmpeg installed, the first command below retrieves just the first provincial programme. The second retrieves all selections into the same segment cache and a different output directory. These commands require access to the public archive. An interrupted retrieval can reuse the saved segments. Supply a fresh output directory for each remux.

```sh
python3 -B recover.py cache 0x16b643a3 --fetch --output first
python3 -B recover.py cache all --fetch --output recordings
```

For an offline reconstruction, place the retained segments at `cache/EPISODE/SEQUENCE.ts` and omit `--fetch`. Add `--frames` to check the six regenerated PNGs. Different FFmpeg builds may produce different MP4 containers or PNG bytes. The original segment hashes are the primary byte checks. The reference build was FFmpeg 9.0.2. The two provincial bulletin excerpts start inside a group of pictures. Their audio starts at zero and their first decodable video frames come within two seconds. Use the full provincial files for the pictures.

With NumPy installed, the following compares the original MP4 copies and writes the raw alignment measurements. For newly remuxed containers use `--remux` only after the segment digests have passed.

```sh
python3 -B align.py recordings > new-alignment.csv
diff -u alignment.csv new-alignment.csv
```

For investigators with the complete preserved directory, `python3 -B check.py --media DIRECTORY` also verifies the source documents, programme metadata, playlists, original segments and local MP4 copies. It reads the four counts, labels and the fourth person’s condition from the preserved IRIB article and checks them against the comparison. HTML and archive metadata can change on subsequent visits.

IRIB produced the broadcasts. Telewebion hosts the archive. The six frames are unmarked extractions, credited in [frames.csv](frames.csv). The [ministry heading](frames/ministry-page-3-heading.png) is a crop from the preserved PDF. The following Poppler command reproduces it. The original broadcast, news and document rights remain with their respective holders.

```sh
pdftoppm -f 3 -l 3 -scale-to 1700 -x 125 -y 127 -W 1070 -H 85 -png -singlefile bern.pdf heading
```
