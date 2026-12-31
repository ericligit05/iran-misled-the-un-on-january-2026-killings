# Where to look for the two projectiles

**Start at the Legal Medicine centre at Kahrizak in Tehran.** In a later interview, a forensic expert recalled showing something beside a body. As he described the ammunition, Iranian state television replayed five seconds from the report in which [a speaker said his team had extracted two projectiles](README.md). The broadcaster places the expert’s account of examining bodies at Kahrizak.

## Five seconds connect the broadcasts

| Programme | What to check |
|---|---|
| IRINN, 13 January 2026, 14:00 news, 26:47–26:52 | The speaker discusses ammunition for a shotgun. **Five seconds later**, at 26:57, he describes extracting two projectiles. |
| IRINN, *Eyewitness*, part one, archived 17 January, 08:22–08:52 | The presenter introduces a Legal Medicine expert and mentions seeing his explanations in the news. |
| 10:17–10:55 | The guest describes police receiving a projectile and examining the type of weapon and angle of fire. His example begins «مثلاً فرض کن» (“suppose, for example”). |
| 18:24–18:47 | He describes pellets and appears to recall showing an image on site, beside a body. His sentence breaks off. He uses the same term «نه‌دونه» (“nine-piece”) heard in the first report. **At 18:34–18:39 the programme repeats the five seconds from the bulletin.** |

IRIB News item 5695178 of 24 January distinguishes a reporter visiting Kahrizak from the Legal Medicine expert. Item 5701357 of 30 January places the expert’s account of examinations there. Both link to the same episode. The source recordings contain graphic images.

Ask the broadcaster for the original recording, the production notes and the identities and roles of the people present. Verify the date and facility before linking either projectile to an individual.

## What can establish whether both objects came from the same body?

**Look for images taken before extraction.** In [a 27 June 2021 visit to Kahrizak, reported by the judiciary’s news agency](https://www.mizanonline.ir/fa/news/734312/), the centre’s internal manager described using radiology to locate projectiles inside the bodies of people who died from gunfire. See «سالن تشریح», the paragraph beginning «در قسمت راست سالن تشریح». If the examination took place there, compare the imaging register, any images and their timestamps with the autopsy report. An image could document the number and location of objects even if investigators can no longer recover them.

1. **The examination report.** On 14 January, [*Shargh* reported from Kahrizak](https://www.sharghdaily.com/fa/tiny/news-1082093) and quoted the instructions posted there. Item 10 says a response on the cause of death and transmission of the examination report require instructions from the prosecutor’s office through the [Judicial Case Management System, SAMP](https://www.mizanonline.ir/fa/news/4864717/). Obtain the questions the prosecutor asked, the signed answer and the transmission record. [Legal Medicine’s own explanation](https://www.mizanonline.ir/fa/news/4738184/) shows how a family could receive a body after sampling and learn the final cause later.
2. **The police receipt.** Item 7 describes waiting for police if identification or a weapons examination was requested. The guest never said police had received these two objects. Seek the receipt and exhibit number for each, the tests performed, the results and the record of who received them. Check which findings reached the people who classified the death.

## Reproduce the picture comparison

We screened the later interview for pictures from the news report and compared changes in the pictures at 30 frames per second. The best alignment put the first report 493.156 seconds ahead of the later programme on their respective clocks. We selected the five seconds around the strongest match and kept that offset fixed.

[The comparison script](replay.py) checks the two file digests and presentation times. It reduces each frame to 144 by 80 greyscale pixels and compares columns 15–127 and rows 10–61, counting from zero. In **149 of 150** pairs, the correlation between pixel values exceeds 0.90. The median correlation between changes four frames apart is **0.992**. The final four comparisons use frames just beyond the interval. A one-second shift in either direction lowers the median brightness correlation in the central three seconds from 0.976 to 0.812 or 0.658.

With Python 3.11 or later, NumPy and FFmpeg, run `python replay.py 0x16b67659_1500.mp4 0x16b69ded_480.mp4` from a folder containing the two indexed excerpts and the script. The numbers measure reuse of moving footage. They cannot identify the speaker or shooter.
