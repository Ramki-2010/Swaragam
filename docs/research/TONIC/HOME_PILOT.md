# Home pilot with three singers -- DRAFT, nothing collected

**Prepared 2027-01-02 on the researcher's instruction (work plan 4.1, 4.2, 5.5). No one has been asked and no voice recorded.** The researcher approves this text, fills section 6, and finds the singers.

## 1. What the pilot is for
To find out whether the procedure works for one person singing at home, and how far two held Sa of the same person differ. **Three singers cannot measure accuracy:** 9 songs of our ragas and 3 of others. No percentage is to be reported from it.
These three singers, and their recordings, are not used again in the full test.

## 2. Who
Three adults (18 or over) who can sing at least 3 of Abhogi, Bhairavi, Kalyani, Mohanam, Saveri, Shankarabharanam and Thodi, and one raga outside these. Not the researcher. Between them each of the seven ragas is sung at least once, and Bhairavi and Abhogi if at all possible.

## 3. What each singer does, about 30 minutes
Their own phone, recorder app, a quiet room, 30 to 50 cm away. Tanpura or shruti app on earphones only.
1. Reads and signs the consent text (section 5). Nothing is recorded before that.
2. **Writes down, before any analysis:** the raga of each of the four songs, the title, and the shruti of the app (for example D#). The sheet is photographed or handed over first. It is the only truth the pilot has.
3. Holds **Sa** for 5 seconds. Short pause. Holds **Pa** for 5 seconds. Short pause. Holds **Sa** again for 5 seconds. Three separate recordings.
4. Sings the scale of the first raga slowly, up and down, once.
5. Sings the four songs, **at least 60 seconds each, better 2 minutes**, in an order drawn beforehand with a fixed seed. Words or "aa" are both fine.
6. Holds Sa once more at the end, to see whether the pitch moved during the sitting.

Per singer: 4 held notes, 1 scale, 4 songs. File names: `S1_sa1`, `S1_pa`, `S1_sa2`, `S1_scale`, `S1_song1` to `S1_song4`, `S1_sa3`. No names in file names. Recordings stay in `pcd_results/home_pilot/` (local, not in the repository).

Why 60 seconds: with the ratio rule, 34 of our 69 clips got their right name from 60 s and 20 from 30 s (`BETTER_SCORES.md` section 9).

## 4. Sa check
`scripts/sandbox_sa_twice.py sa1 sa2 sa3 --pa pa` gives the distances in cents; tested on synthetic tones only.
- **Sa1, Sa2, Sa3** show how steady a singer's own Sa is. **Pa** guards against the other error: two notes can agree and both be Pa (that happened with one of three earlier clips). A Pa far from a fifth above means "ask again".
- **No pass mark is set.** What is known: on the 62 external recordings with TDMS and the ratio rule, right names fell from 48 to 40 when Sa was 10 cents off, to 34 at 20 and 27.5 at 30 (`BETTER_SCORES.md` section 10). Measuring itself is good to about 2 cents on
  synthetic tones with harmonics (`BETA.md`). The pilot shows what real singers do; the mark is chosen after it and before the full test.
- The Sa used for the songs is the middle value of the three. Each song is also scored with each single Sa, to see how much the choice matters.

## 5. Consent text (plain language, to be given in the singer's own language as well)
> **Test recordings for Swaragam.** Swaragam is a private research project on recognising Carnatic ragas from singing. It is run by [name, contact].
>
> **What we ask.** You sing a few held notes, a scale and four songs on your phone and give us the recordings and a sheet with the raga names. It takes about 30 minutes. There is no payment and no risk we know of beyond the use of your voice recording.
>
> **What we do with them.** We use them only to test whether the program gives the right raga on home singing. We keep them on one computer, without your name in the file names. We do not publish them, pass them on, put them online or use them to train a model. Results are
> described without your name. The raga names of the songs and numbers such as the pitch of your Sa may be published.
>
> **How long.** We delete the recordings on [date] at the latest.
>
> **Your choice.** Taking part is voluntary. You may stop at any time, and you may ask us at any time, without giving a reason, to show you your recordings or to delete them; we do so within [number] days. Write to [contact].
>
> [ ] I am 18 or older. [ ] I have read this and my questions were answered. [ ] I agree that my recordings are used as described.
>
> *Optional, separate:* [ ] The recordings may also be kept for later tests of Swaragam until [date].
>
> Name, date, signature (kept apart from the recordings)

**Law, not legal advice.** India's Digital Personal Data Protection Rules were notified in November 2025; the duties on consent notices are reported to start 18 months later, in May 2027 ([PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2190655),
[Legal500](https://www.legal500.com/intelligence/india/privacy/a-closer-look-at-the-dpdp-rules-2025)). Whether a private pilot falls under them, and the law where the singers live if that is not India, is **not established**. The text already names purpose, use, duration, withdrawal and contact.

## 6. For the researcher to fill in first
| Point | Note |
|---|---|
| Name and contact in the consent text | |
| Delete-by date, and days to answer a request | |
| The three singers | |
| Which ragas each sings, and the fourth, outside raga | Together all seven, if possible |

## 7. Reading, fixed beforehand
- Scored once with v1.4 (the beta), v1.5.0 and TDMS with R = 0.7549, each at 30 s, 60 s and full. For each song: right, wrong, not sure, refused; and whether the cause is the Sa or the raga.
- The page refuses a song when the singer answers "No, it is another raga"; outside songs are therefore scored with the scripts, not the page.
- **The pilot succeeds if** all recordings could be used, the sheet was filled in before analysis, and the Sa distances are known for all three singers. That decides whether the full test (7 singers, 28 songs) can start. The raga answers are reported song by song and decide nothing.

## 8. Intake tool (2027-01-02)
`scripts/home_pilot_intake.py S1 --new` makes the singer's folder and an empty sheet. `scripts/home_pilot_intake.py S1` then refuses to do anything until the sheet (raga names, shruti, consent date) is complete and all nine recordings are there; it stores the sheet's fingerprint, checks that
songs last at least 60 seconds, and reports the three Sa and the Pa. It names no raga. Tried with synthetic recordings only. Section 6 must be filled in first.
In section 7, rule B of `OUTSIDE_RAGAS_DRAFT.md` is not added: it failed its gate.
