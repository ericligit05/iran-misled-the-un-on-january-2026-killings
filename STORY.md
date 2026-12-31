# How Iran accounted for the January 2026 killings

[Read the investigation](README.md), [open the source exhibits](exhibits/Exhibits.pdf) or [check a specific page of Iran’s report](concordance/README.md).

## The Rasht records answer both challenges

<a href="publication/README.md"><img src="exhibits/plate-05.jpg" width="680" alt="Iran’s foreign minister asked critics to add one name to the national list of the dead. The president asked for two more ID numbers. Rasht recorded 13 people whose names and last six ID digits appear on neither national list."></a>

[Araghchi on ABC](https://abcnews.go.com/Politics/week-transcript-3-1-26-iranian-foreign-minister/story?id=130640476), [Pezeshkian on Fox News, 12:34 to 13:02](https://archive.org/details/FOXNEWSW_20260924_220000_Special_Report_With_Bret_Baier/start/720/end/840), and [The President’s published text](https://pezeshkian.ir/ID/41441).

The 13 are missing from the lists. Iran may already have counted them in the total of 3,117. We set aside seven other records that could match under different spellings. Five of the 13 survive a test that discards even an unrelated hit on just the last four digits and any name within four edits. [Rasht release and selection rules](publication/README.md)

## Iran’s own list falls 79 entries short

<a href="publication/README.md#what-iran-represented-to-the-un"><img src="exhibits/plate-06.jpg" width="680" alt="Iran told UN experts it had published the names of everyone killed during the January unrest. Iran reported 3,117 deaths. The President’s revised list contains 3,038 entries, a gap of 79."></a>

[Iran’s reply to the UN, PDF p. 3](https://spcommreports.ohchr.org/TMResultsBase/DownLoadFile?gId=39605#page=3), [Araghchi’s statement, 21 February](https://x.com/araghchi/status/2025048794677604842), and [Recount the rows](publication/README.md#what-iran-represented-to-the-un).

The passage appears in the third bullet on printed page 2. The [government had invited corrections](https://www.mizanonline.ir/fa/news/4879985). Establishing which cases the official total includes requires the underlying register.

## No local ID matches inside the new sequence

<a href="register/README.md"><img src="exhibits/plate-08.jpg" width="680" alt="We matched names on Iran’s revised list of the dead to local records in Gilan before comparing ID digits. We could check 15 of the 97 new ID endings. All 15 disagreed with the local records."></a>

[The matching rules](register/README.md), [Comparison totals](register/id-check.json), and [Reproduction instructions](register/METHOD.md).

All 15 conflicting pairs differ in at least five positions. These are different records from the 13 unmatched Rasht cases. They have a matching name in the revision.

## Iran added 97 ID endings. Of those, 84 fell within 85 consecutive numbers.

<a href="register/sequence.md"><img src="exhibits/plate-07.jpg" width="680" alt="Iran said the six digits beside each name on its list of the dead came from that person’s national ID. All 97 new endings in the revision fit within 103 numbers. Only one number separates runs of 55 and 29 consecutive endings."></a>

[Correction notice](https://president.ir/fa/163442), [Data behind the figure](register/strips.json), and [Reconstruct the two sequences](register/sequence.md).

The President’s Office presented the six digits beside each name as part of that person’s national ID. We [checked the names against local lists](register/README.md). The local records confirmed **64 of 70** ID endings from the first list. **All 15 new endings we checked differed.** The 15 cases include 12 in the group of 55 and three in the group of 29. [Araghchi cited the published IDs when defending the toll.](publication/README.md#the-challenge-in-the-speakers-own-words)

Each strip shows the 103 consecutive values with the most ID endings on that list. At the pale bar between the groups of 55 and 29, the ID ending increases by two instead of one. The first list contained **no** numbers in the range the 97 occupy.

## A digit that could not have come from the full ID

<a href="register/alignment/README.md#could-the-compilers-have-copied-the-wrong-six-digits"><img src="exhibits/plate-20.jpg" width="680" alt="Iran told the UN its data on 3,117 deaths were “reliable and verified”. Of 11 new entries we checked in Rasht, nine contain a digit that appears nowhere in the person’s full national ID."></a>

[Iran’s note to the Council](publication/README.md#what-iran-represented-to-the-un) · [The comparison](register/alignment/README.md#could-the-compilers-have-copied-the-wrong-six-digits) · [Reproduce the result](register/extraction.py)

## The full IDs in Rasht predict the order of the names in the revision

<a href="publication/README.md#the-names-follow-the-full-ids-even-though-the-digits-disagree"><img src="exhibits/plate-18.jpg" width="620" alt="Iran’s revised list of the dead gives 11 people in Rasht new six-digit ID endings. Local records give all ten digits. Sorting the names by those ten-digit IDs reproduces Iran’s exact order. The last six digits match in none of the 11 cases."></a>

We matched the names before looking at the numbers. For comparison, [21 of the 22 ID endings Iran carried over from the first list](publication/README.md#did-the-numbers-agree-when-the-names-matched) agreed with Rasht. The remaining one differed by a single digit. [Nine of the 11 new numbers include a digit that appears nowhere in the full local ID.](register/alignment/README.md#could-the-compilers-have-copied-the-wrong-six-digits) [Reproduce the calculation](register/rasht.py) or [inspect the counts](register/rasht.json).

## The revision removed two names on lists of children killed in January

<a href="children/README.md"><img src="exhibits/plate-09.jpg" width="680" alt="Two names on lists of children killed in the protests appeared on Iran’s first national death list. Each belonged to a pair of entries with the same six ID digits. The revision dropped all four entries."></a>

[The children’s records](children/README.md), [Alternative ages and names](children/METHOD.md), and [Every change to repeated endings](register/README.md#how-the-lists-changed).

Iran Human Rights gives the children’s ages as 16 and 17. The presidential files contain no birth dates. The civil register can resolve the identities behind these entries.

## The police chief reported deaths before the minister denied any

<a href="chronology/README.md#what-the-national-police-chief-said-on-day-eight"><img src="exhibits/plate-16.jpg" width="680" alt="Iran’s foreign minister said no one died during the first eleven days of protests, 28 December to 7 January. On 4 January, day eight, Iran’s police chief had already reported deaths by gunfire."></a>

[Iran’s police chief, 27 seconds into his 4 January warning](https://t.me/iribnews/310578), [the same words 28 seconds into the Fars clip](https://t.me/farsna/406999) and [the foreign minister’s denial 2 minutes and 32 seconds into the interview](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=152s).

## The prosecutor confirmed a case before the minister denied any deaths

<a href="chronology/README.md"><img src="exhibits/plate-11.jpg" width="680" alt="Iran’s foreign minister said no one died during the first eleven days of protests, 28 December to 7 January. On 31 December, day four, Lorestan’s deputy governor reported a death in Kuhdasht. The man’s name and father’s name match both presidential lists."></a>

In the [Al Jazeera interview](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=78s) the dates come first. The [denial follows at 02:32](https://www.youtube.com/watch?v=Hv_UNXMHpys&t=152s). The [provincial account](https://www.mehrnews.com/news/6709143/) and [the prosecutor’s confirmation](https://www.mizanonline.ir/fa/news/4875025/) establish what officials had already reported. [Check the judicial case against the President’s lists](chronology/README.md).

## The photograph cannot show a January 2026 seizure

<a href="photographs/kerman/README.md"><img src="exhibits/plate-01.jpg" width="680" alt="Iran’s Foreign Ministry attributed these guns to terrorists in January 2026. Iran sent the same photo to the UN. The wider photo had already appeared in a February 2025 report on a police raid in Kerman."></a>

[Iran’s January caption on page 30](photographs/pages.pdf#page=7) attributes the guns to terrorists. The [UN edition on page 32](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=32) keeps the photograph. [Young Journalists Club](https://www.yjc.ir/fa/news/8911535/) published the [full image](https://cdn.yjc.ir/files/fa/news/1403/11/23/20338747_189.jpg) on 11 February 2025. [Follow the crop from the Kerman report to the UN](photographs/README.md).

## Iran printed Tehran in the caption while the hidden metadata identifies Mobarakeh

<a href="photographs/editions/README.md"><img src="exhibits/plate-10.jpg" width="680" alt="Iran’s report to the UN placed this mosque in Tehran. The same file’s hidden photo description names Mobarakeh, 380 km away. The Foreign Ministry’s booklet correctly labels the same photo and shows the Tehran mosque on the next page."></a>

[Page 18 of the UN report](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=18) and [the January Persian edition](https://rome.mfa.gov.ir/files/italy/newsattachment/2026012615084889472648531.pdf#page=16) both carry the hidden label. The three pictures above come from the UN report and [pages 11 and 12 of the Foreign Ministry booklet](https://bern.mfa.ir/files/en337/Religious%20Sites.pdf#page=11). [Inspect the metadata and the two locations](photographs/README.md).

## Three photographs of damage were already in print in 2022

<a href="photographs/book/README.md"><img src="photographs/book/comparison.jpg" width="620" alt="Photographs published by DW Persian, The Independent and CNN in 2022 beside the three images in the Foreign Ministry’s book on January 2026."></a>

The [Foreign Ministry’s separate book](photographs/book/README.md) prints these three photographs seven times. Only the street fire also appears in [the report Iran sent to the UN](photographs/README.md#e20-the-street-fire-was-pictured-in-2022).

## Iran omitted every reference to the protests when quoting the UN Mission

<a href="statement/README.md"><img src="exhibits/plate-14.jpg" width="680" alt="In a report to the UN Security Council, Iran’s Foreign Ministry quoted UN investigators condemning US and Israeli airstrikes on Iran. The ministry left out all three paragraphs in which the UN investigators mentioned Iran’s protests."></a>

[UN Mission, 4 March](https://www.ohchr.org/en/press-releases/2026/03/statement-independent-international-fact-finding-mission-islamic-republic), [Iran’s report, page 654](https://digitallibrary.un.org/record/4125016/files/S_2026_637-EN.pdf#page=654) and [the two cuts in the printed text](statement/record.md).

The Mission also published the missing paragraph about the crackdown [in March, four months before Iran’s report](https://digitallibrary.un.org/record/4119520/files/A_HRC_61_60-EN.pdf#page=19). The second, longer cut bears an ellipsis. It also removes criticism of military action by several parties.

## Iran gave different child death tolls for the same wars

<a href="statement/children/README.md#which-deaths-did-iran-include-in-the-623"><img src="statement/children/figures.jpg" width="620" alt="Security Council and UNIDO records show 254 and 623 children respectively. The Martyrs Foundation published 623 in a total that included January."></a>

The Committee asked [separate questions about deaths in the protests and in armed conflict](statement/children/README.md#irans-replies-to-the-committee-on-the-rights-of-the-child). Which events did the [two counts of 623](statement/children/README.md#which-deaths-did-iran-include-in-the-623) include?

## What the Guards told applicants aged twelve and up

<a href="children/patrols/README.md"><img src="exhibits/plate-17.jpg" width="680" alt="The UN Committee on the Rights of the Child asked Iran for figures on recruiting children for duties including patrols and checkpoints. Iran listed relief and cultural work. Its March Basij recruitment notice led with patrols and checkpoints."></a>

[State TV at 00:43](https://t.me/iribnews/326129), [the written call for volunteers](https://defapress.ir/fa/news/822608/) and [Iran’s description of the campaign, paragraph 99](https://documents.un.org/api/symbol/access?s=CRC/C/IRN/RQ/5-6&l=en&t=pdf#page=18). [Seven accounts of boys with Basij units, on patrol or at checkpoints](children/patrols/README.md#seven-cases-relevant-to-the-requested-figures).

## Whose age did Iran check?

<a href="children/patrols/README.md#what-iran-told-the-committee"><img src="exhibits/plate-21.jpg" width="680" alt="Iran told the UN Committee on the Rights of the Child that children could not have joined its Basij campaign because they could not own SIM cards. In a separate reply on child internet safety, Iran explained how a child could use a family’s existing line."></a>

[Both replies, the government’s account of SIM card ownership and the question about patrols](children/patrols/README.md#what-iran-told-the-committee).

## State TV said who killed 28 of the 153 people who died in Gilan

<a href="broadcasts/gilan/README.md"><img src="exhibits/plate-19.jpg" width="680" alt="State TV said police and security forces killed 28 people in Gilan. It called them “terrorist operatives”. Iran’s report to the UN omitted that account of who killed them."></a>

The [written story](https://www.iribnews.ir/fa/news/5694736/) reports 153 deaths in Gilan and classifies 125 as martyrs. [At 13:55 in the 20:00 bulletin on 23 January](https://telewebion.ir/episode/0x16b73ae3), the reporter says police and security forces killed the other 28. [Compare the two bulletins with Iran’s report to the UN](broadcasts/gilan/README.md). All 28 could have been counted among the 690 the minister called terrorists. The broadcast supplies an attribution that the national classification does not.

## The official who explained the 690 left cases open

<a href="classification/690.md"><img src="exhibits/plate-03.jpg" width="680" alt="Iran’s foreign minister labelled 690 of the January dead “terrorists”. Two days earlier, the State Security Council secretary said some might be ordinary citizens. Their cases were still under review."></a>

[State Security Council secretary, 21 January](https://www.iribnews.ir/fa/news/5693191/) and [Foreign minister’s figures, 23 January](https://www.mizanonline.ir/fa/news/4878109/).

The secretary also said the group might include armed attackers. The underlying decisions would show how officials resolved the cases still under review. [Iranian accounts of killings by security forces](classification/pursuit.md)

## A bystander killed by police could count as a martyr

<a href="classification/README.md"><img src="exhibits/plate-02.jpg" width="680" alt="Iran told the UN that terrorist operations killed 2,427 people. Iran also counted 2,427 martyrs. Khamenei said bystanders qualified as martyrs whoever fired. That rule could include a bystander shot by police."></a>

[Iran’s statement to the Human Rights Council](https://hrcmeetingsold.ohchr.org/HRCSessions/HRCDocuments/93/OTH/93_18842618_5e2e9b05-84b9-417b-a755-6dfe937bfe94.docx) and [Khamenei’s remarks on bystanders, 02:12–02:24](https://snn.ir/fa/news/1371444/). [His office’s English translation](https://web.archive.org/web/20260225055605/https://english.khamenei.ir/news/12096/Strongest-military-in-the-world-may-be-struck-so-hard-it-cannot).

[Iran’s report, p. 22](https://digitallibrary.un.org/record/4110961/files/A_80_717--S_2026_363-EN.pdf#page=22) and [Office of the Supreme Leader, Persian original](https://web.archive.org/web/20260707143051/https://farsi.khamenei.ir/speech-content?id=62663).

Khamenei blamed the enemy for creating the circumstances in which bystanders died. That judgment leaves open who fired each shot. [The evidence provincial officials said they used](classification/README.md). [Who signed the papers](command/README.md)

## State television changed its description of 29 deaths between the 13:30 and 16:00 bulletins

<a href="broadcasts/README.md"><img src="exhibits/plate-04.jpg" width="680" alt="Iranian state TV reported 29 deaths in four towns on 10 January. It called the dead rioters or attackers. The 16:00 bulletin repeated the same four counts and called all 29 “armed terrorists”."></a>

[13:30 bulletin](https://telewebion.ir/episode/0x16b643a3), [16:00 bulletin](https://telewebion.ir/episode/0x16b64636), and [Persian and English for all four towns](broadcasts/PASSAGES.md).

The first bulletin already accused armed terrorists of attacking sites. What changed was the description of the people who died. The pictures above show the repeated footage. The words come from the narration at the audio times given. [Check the individual frames](broadcasts/frames.csv)

## One claim exceeds the national total for a year

<a href="classification/forensics/README.md"><img src="exhibits/plate-12.jpg" width="680" alt="Iran’s parliamentary security committee chair said knives and similar weapons killed 1,100 people during the January unrest. Iran’s Statistical Centre reported 991 deaths in that category nationwide for the entire year, 109 fewer."></a>

Compare [the account of the speech](https://shahecheragh.ir/info.aspx?type=n&id=232960) with [the annual row in table 5-10](https://amar.org.ir/Portals/0/Articles/ghozaresh.farhangi.01.1405.pdf#page=84). The two sources use the same term. [The forensic categories and three editions of the national tables](classification/forensics/README.md) let investigators test whether both sources counted the same injuries in the same way.

## The second broadcast omitted the recovery of two projectiles

<a href="broadcasts/recovery/README.md"><img src="exhibits/plate-13.jpg" width="680" alt="A speaker on Iranian state TV said his team had recovered two projectiles from a body. The next day, state TV replayed part of his account of the injuries but left out the recovery. In the 13 January bulletin the recovery is at 26:57. The passage the UN later quoted begins at 27:26."></a>

At 26:57 in the 13 January IRINN bulletin the speaker describes removing two projectiles from one body. At 27:26 he begins the passage on ammunition that [the UN Mission later quoted in paragraph 34](https://documents.un.org/api/symbol/access?s=A/HRC/63/61&l=en&t=pdf#page=6). The 14 January edit leaves out the recovery. [Compare the broadcasts line by line](broadcasts/recovery/README.md) and [trace a third broadcast to Kahrizak](broadcasts/recovery/follow-up.md).

## What the Secretary’s statement about machine guns leaves open

<a href="command/machine-guns.md"><img src="exhibits/plate-15.jpg" width="680" alt="Iran’s State Security Council secretary blamed attackers with a machine gun for January killings. He said Iran’s urban forces had none. Tehran’s Revolutionary Guards displayed these mounted machine guns at a 2024 exercise that included riot control and hostage rescue."></a>

[State television, 21 January](https://www.iribnews.ir/fa/news/5693191/), [Tasnim, photograph 14](https://newsmedia.tasnimmedia.com/Tasnim/Uploaded/Image/1403/07/03/1403070320501713831050174.jpg) and [the UN Mission, paragraph 36, note 59](https://www.ohchr.org/sites/default/files/documents/hrbodies/hrcouncil/sessions-regular/session61/ahrc61crp-2.pdf#page=10).

The secretary may have meant the equipment of ordinary police. [The type of weapon alone cannot exclude the Guards.](command/machine-guns.md) The duty roster and issue records would identify which forces were present and what they carried.
