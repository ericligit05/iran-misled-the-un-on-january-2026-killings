# Three photographs from 2022 appear seven times in Iran’s book on January 2026

On [printed page 142](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=140) of *From Peaceful Protest to Riot, Sedition, and Terrorist Actions*, Iran’s Foreign Ministry introduces a collection of photographs of damage to public property in January 2026. It tells readers, “The following collection of images depicts only a fraction of this destruction and damage.”

**Three pictures in that collection had already appeared in 2022.** The Ministry also used the street fire three times and the motorcycle once earlier in the book. The seven appearances are the same in the [London](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf) and [Helsinki](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf) copies. The PDF page number is two less than the printed page number.

![Three earlier news photographs beside the copies on printed pages 159, 160 and 189](comparison.jpg)

| Photograph | Publication in 2022 | Printed pages in the Ministry book |
|---|---|---|
| Street fire | [DW Persian, 20 September 2022](https://www.dw.com/fa-ir/a-63187405), credited to NNSRoj | [19](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=17), [85](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=83), [112](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=110), [159](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=157) |
| Car in smoke | [The Independent, 1 November 2022](https://www.independent.co.uk/news/iran-ap-united-states-united-arab-emirates-dubai-b2215065.html), Associated Press | [160](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=158) |
| Burning police motorcycle | [CNN, 12 December 2022](https://www.cnn.com/2022/12/12/middleeast/iran-executes-second-protester-intl-hnk/index.html), WANA via Reuters | [92](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=90), [189](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=187) |

**Only the street fire also appears in [Iran’s 47-page report to the UN](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=19).** On page 19 the report dates the firefighting operations to 8 and 9 January. It gives no date for the photograph. [Tasnim had already published the narrower crop in January 2023](https://www.tasnimnews.ir/fa/news/1401/10/21/2835372/).

## The date on the car photograph

[HispanTV, 26 January 2026](https://www.hispantv.com/noticias/politica/639282/iran-desmiente-servicios-medicos-alborotadores-detenidos), captioned the photograph “Los disturbios violentos en Teherán, Irán, 9 de enero de 2026.” In English, “Violent unrest in Tehran, Iran, 9 January 2026.” **That date is impossible.** The Associated Press photograph was in print more than three years earlier. [NBC News](https://www.nbcnews.com/news/world/iran-executes-3-men-violence-anti-government-protests-rcna85215) dates the scene to 27 October 2022. The January date appears in HispanTV’s caption. The Ministry book gives the date of the collection as a whole.

For the motorcycle, [Iran’s Press TV published the photograph on 22 September 2022](https://www.presstv.co.uk/Detail/2022/09/22/689659/Islamic-Revolution-Guards-Corps-IRGC-violent-protests-police-station-Mahsa-Amini). Its caption dates the scene to 20 September. CNN gives 19 September. Both publications establish the year.

## How to check the photographs

The street fire has the same pedestrians, car roof and signpost. In the second pair, compare the smoke, the reflection on the windscreen and the positions of the people by the car. In the third, compare the vehicle roofs, lane markings and outline of the flames.

We also compared the three earlier photographs with **357 images in the London file, 258 in the Helsinki file and 25 in the report to the UN**. Each of the seven appearances in the London book matched its earlier photograph at 184 to 389 points in the same geometric arrangement. The Helsinki copies matched at 291 to 704 points. The UN street fire matched at 1,074. **No other pairing with those three earlier photographs scored above five.**

The [complete results](scores.csv) include four more comparisons against copies from HispanTV, Press TV, Tasnim and NBC. For example, the HispanTV photograph matches the car on printed page 160 at 272 points in London and 475 in Helsinki. These counts measure image correspondence. Publication dates come from the articles.

### Reproduce the comparison

The [source table](sources.csv) lists three PDF files and seven photographs. Save them under the listed filenames in one directory. The [program](compare.py) checks each SHA-256 digest before reading the pictures. A resized or recompressed web image may look the same but have a different digest. Use the recorded edition for an exact comparison.

From this directory with Python 3.12, run

```sh
python3 -m pip install opencv-python-headless==5.1.0.95 numpy==2.6.0 pypdf==6.21.4
python3 -B compare.py /path/to/source-files > rebuilt.csv
```

The program reads JPEGs drawn directly on PDF pages. It counts each image object once per page and rejoins the three horizontal strips on PDF page 17 of the London copy. It corrects for reflections in the page drawing instructions, including the street fire on PDF page 83 in Helsinki. It does not search nested forms or other image formats.

For each SIFT feature in a PDF image, the nearest source descriptor must be less than 75% as distant as the second nearest. Each source feature counts once. The score is the number of pairs that fit one affine transformation within three pixels of the PDF image, using RANSAC. Numerical results can vary slightly by platform.

[Other photographs in the report to the UN](../README.md) · [The film illustrating damage to schools](../minister/README.md#what-the-film-shows)
