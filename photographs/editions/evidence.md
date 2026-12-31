# How to check the ministry and UN editions

## Which record comes first?

The earliest posting we found with this conflict is [Rome’s English edition](https://italy.mfa.gov.ir/en/newsview/782088), dated 26 January 2026 at 14.57. The [Persian notice](https://rome.mfa.gov.ir/portal/newsview/782092) gives the date as ۱۴۰۴/۱۱/۰۶, the same day, at 15.08. The English and Persian attachment paths contain the corresponding dates and minutes. The server dates the last modification of the Persian PDF to the same minute, 11.38 UTC or 15.08 in Iran.

The [Persian PDF](https://rome.mfa.gov.ir/files/italy/newsattachment/2026012615084889472648531.pdf#page=1) has the earlier internal date, 25 January at 17.51 Iran time. Its cover credits the Foreign Ministry’s legal and international affairs office. The [English PDF](https://italy.mfa.gov.ir/files/italyen/newsattachment/2026012614571535117463258.pdf#page=1) names the ministry and carries 26 January at 09.45 Iran time. The [booklet](https://bern.mfa.ir/files/en337/Religious%20Sites.pdf#page=1) carries 19 January internally. Its Bern server reported 3 February as the last modification.

If either embassy notice opens an error page, use the direct PDF links above. The [source register](sources.tsv) identifies both saved notices and the exact editions they linked to. The Persian and English captions can be checked in those PDFs.

These are dates displayed by the publishers or stored in files and server records. We have no independent capture of the Rome postings on 26 January. The dates alone cannot establish which picture file an editor copied or when a particular reader saw it.

## What the Persian says

On [page 16](https://rome.mfa.gov.ir/files/italy/newsattachment/2026012615084889472648531.pdf#page=16) the caption begins «مسجدالرسول در تهران», Al-Rasoul Mosque in Tehran. It says terrorists set the mosque on fire.

The alternative description attached to the upper photograph reads «تخریب اموال عمومی توسط اغتشاشگران - مبارکه اصفهان». In English, “Destruction of public property by rioters — Mobarakeh, Isfahan.” It supplies the location. It gives no mosque name. The attribution to rioters is part of the description.

On [page 15](https://rome.mfa.gov.ir/files/italy/newsattachment/2026012615084889472648531.pdf#page=15) the caption identifies an interior in Sarableh, Ilam. No hidden description identifies Sadra on this photograph. The [booklet puts the hall and exterior together under Sadra](https://bern.mfa.ir/files/en337/Religious%20Sites.pdf#page=9). The [Finland volume](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf#page=120) puts the heading and exterior on printed page 122. The next page repeats the hall from printed page 18 using image 939. That full-page photograph has no separate caption.

## Which image carries the hidden description?

Each row identifies a PDF page, the stored image drawn on it, the marked content number for that drawing and the figure that supplies the description. All four figures give exactly the same Persian text.

| File | PDF page | Image | Marked content | Figure | Printed location |
|---|---:|---:|---:|---:|---|
| [Ministry booklet](https://bern.mfa.ir/files/en337/Religious%20Sites.pdf#page=11) | 11 | 64 | 6 | 258 | Mobarakeh |
| [Rome Persian](https://rome.mfa.gov.ir/files/italy/newsattachment/2026012615084889472648531.pdf#page=16) | 16 | 175 | 4 | 2234 | Tehran |
| [Rome English](https://italy.mfa.gov.ir/files/italyen/newsattachment/2026012614571535117463258.pdf#page=16) | 16 | 173 | 4 | 610 | Tehran |
| [UN English](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=18) | 18 | 90 | 4 | 413 | Tehran |

Alternative text describes an image for people using [screen readers](https://www.w3.org/WAI/WCAG21/Techniques/pdf/PDF1). It is absent from ordinary printed pages. Here it is stored in the PDF’s structure and in the [UN Word file](https://documents.un.org/api/symbol/access?s=S/2026/363&l=en&t=docx). In the latter, both the drawing and its picture have the same description. Relationship `rId29` points to `word/media/image12.jpeg`. The preceding hall and following interior use `rId28` and `rId30` and have no such description.

All seven nonempty figure descriptions in the Persian report recur in the same order in the English report. All eight English edition descriptions recur in order in the UN PDF. The [other five UN language files](languages.tsv) preserve the English annex and all three image streams. The footnote to [Iran’s letter](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=1) says the report circulates only in the language of submission. The six editions reproduce one account.

## What the untagged embassy copies show

[Bangkok’s English report](https://bangkok.mfa.ir/files/en299/Pages/legal%20perspective.pdf#page=16) and [Lahore’s Persian report](https://lahore.mfa.gov.ir/files/Lahore/newsattachment/2026012614590193325864371.pdf#page=16) have no PDF structure tree. They retain the printed locations and the three identical JPEG streams from the corresponding Rome editions. The page drawing instructions match Rome on 44 of 45 English pages and 43 of 44 Persian pages. In both cases page 2 retains the original instructions within 33 additional bytes. The files establish close reuse. They cannot identify the direction of copying.

The [London](https://london.mfa.ir/files/en290/newsattachment/2026020217090512452418637.pdf#page=16) and [Helsinki](https://helsinki.mfa.gov.ir/files/finland/newsattachment/2026020620064868613857264.pdf#page=16) collections also lack the structure tree. Both print the conflicting locations on PDF pages 16 and 122. Only the Helsinki comparison here relies on repeated use of the very same interior image object.

## Was there a correction?

As of 30 December 2026, UN Digital Library searches under [S/2026/363](https://digitallibrary.un.org/search?ln=en&p=S%2F2026%2F363%2A&f=symbol&of=xm&rg=25) and [A/80/717](https://digitallibrary.un.org/search?ln=en&p=A%2F80%2F717%2A&f=symbol&of=xm&rg=25) returned only record 4110961. Exact searches for a first corrigendum under [the Security Council symbol](https://digitallibrary.un.org/search?ln=en&p=S%2F2026%2F363%2FCorr.1&f=symbol&of=xm&rg=25) and [the General Assembly symbol](https://digitallibrary.un.org/search?ln=en&p=A%2F80%2F717%2FCorr.1&f=symbol&of=xm&rg=25) returned no record. The same search found [a known corrigendum](https://digitallibrary.un.org/search?ln=en&p=S%2F2017%2F639%2FCorr.1&f=symbol&of=xm&rg=25). This check covers the public catalogue under those symbols. It cannot establish whether anyone raised the error privately.

## Reproduce the comparison

The [source register](sources.tsv) gives file names relative to the photographs supplement, direct links, page numbers, byte counts and SHA-256 digests. The embassy notices and files are preserved for review because some links have returned access errors. The [offline check](check.py) uses the preserved editions. It verifies the digests, attachment links, caption wording and image references without contacting any site.

```sh
python3 -m pip install pypdf==6.21.4 Pillow==13.0.0
python3 check.py /path/to/supplements/photographs
```

Compare the output with the [image references and encoded image digests](images.tsv). The final three lines give mean absolute differences per RGB channel against the UN PDF, in hall, exterior and interior order, on the 0 to 255 scale. This calculation decodes the stored JPEG streams directly. Software that re-encodes JPEGs before comparison can give slightly different values. The object references and encoded digests are independent of that calculation.

To check the five additional language editions, put the files listed in [languages.tsv](languages.tsv) in a separate directory and add `--languages /path/to/directory`. Compare the additional lines with the [five sets of references](language-images.tsv).
