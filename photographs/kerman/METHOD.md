# Locating the crop in the 2025 photograph

The photograph on [page 32 of Iran’s submission](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=32) matches a square on the right side of the [Young Journalists Club photograph](https://cdn.yjc.ir/files/fa/news/1403/11/23/20338747_189.jpg). The same square appears in [Tasnim’s January post](https://t.me/Tasnimnews/383784). Only the later copies carry Tasnim’s logo and border. This identifies a common image without establishing who cropped it or how the ministry obtained it.

## Comparing the files

The YJC photograph is 1,020 pixels wide and 463 high. A square spanning its height has 558 possible horizontal positions at one-pixel intervals. The [script](verify.py) tests them all against the entire embedded picture in each document. At 1,764 regularly spaced points it compares red, green and blue values with those at the corresponding positions in the later image, allowing for different widths and heights.

The best position for the UN PDF starts at column 550, counting from zero. The mean absolute difference per colour channel there is **4.598 on a scale of 0 to 255**. The median across all positions is 53.935. At column 550 the mean over all 214,369 pixels in the square is 5.061. The logo, border and compression differences remain in the comparison.

The [results](comparisons.csv) give the best and second-best positions’ scores. Nearby positions can give similar scores. The UN Word copy, four January PDFs and the Tasnim post all match best at column 550. The two smaller copies in the Helsinki volume match at 551 on [PDF page 26](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf#page=26) and 550 on [PDF page 109](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf#page=109). The four January PDFs contain exactly the same JPEG bytes. None of these republications independently confirms a seizure.

## Reproducing the comparison

Save the [YJC image](https://cdn.yjc.ir/files/fa/news/1403/11/23/20338747_189.jpg) as `yjc.jpg` and the [UN report](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf) as `S_2026_363.pdf` in one directory. These two files suffice for the central comparison. To reproduce every row, add the seven other files named in [comparisons.csv](comparisons.csv). The [source register](sources.csv) gives links and SHA-256 digests. The Tasnim source is the 800 by 800 image attached to the post.

```sh
python3 -m pip install pypdf==6.21.4 Pillow==13.0.0
python3 verify.py /path/to/originals
```

The script reads the cited image objects directly, verifies the input file digests and writes a table to standard output. The Word picture is `word/media/image23.jpeg`, relationship `rId40`. The UN PDF image is object 130. JPEG decoders can produce small differences in the scores.

## What the dates and captions establish

The Internet Archive’s February records identify the URLs and successful capture times. The July article preserves the reference to the image. The comparison uses the published YJC file. The archived JPEG was unavailable for a separate comparison.

The [Kerman reporting](https://www.mehrnews.com/news/6375764/) and the four visible guns support the connection. Other uses show the limits of a press caption. [Asr Iran’s version of the Kerman story](https://www.asriran.com/fa/news/1036686/) currently shows a different photograph of numerous long guns. Conversely, the ministry reprinted the Tasnim composition [below a Kermanshah inventory listing one pistol](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf#page=109). The location on a page cannot by itself identify the guns.

The decisive evidence is the date of the photograph and the ministry’s explicit January caption. Even if the picture had already been a file photograph when the Kerman story ran, it would still predate the protests.

[Return to the comparison](README.md)
