# Home-beta recogniser

Authorised by the researcher 2026-12-26: a recogniser that takes the singer's Sa, with separate beta
models, **for home testing only**. Production code, the frozen cache and the v1.3.2 baseline are
unchanged. Nothing is replaced, so no ADR.

## What it is
- `scripts/beta_build_models.py`: per-raga means of dataset v1.4.0 into `pcd_results/beta_models/v1.4/` (local).
- `scripts/beta_recognize.py`: Sa required (note name, Hz, or a recording of a held Sa), extraction settings as for the models, repaired
  gate (BUG-021, BUG-022), production scoring, weights and margins. Answers: named, cant_tell, couldnt_process.
  The 72-bin histogram is unchanged (S72 of `BINS_TEST.md` is not used).

## Checks (2026-12-26, `scripts/sandbox_beta_checks.py`, output under `Tonic results/`)
1. Leave-one-out through the beta code gives 32/8/29 of 69, right raga first 48: equal to v1.4.0.
2. From audio, `f0` and gated cents equal the stored arrays on 3 clips (Mohanam, Kalyani, Saveri).
3. **Exploratory**, rule in the script before the run, nothing tuned: replacing only the held-out clip's Sa by
   the nearest equal-tempered semitone (a 12-note picker) gives 29/14/26, right raga first 42. Sa moved by a
   median 9 cents, at most 49. *Interpretation:* twelve buttons are too coarse on these clips; the app should
   measure the singer's Sa. These clips were not tuned to A4 = 440 by intention, and the outcomes are fragile
   (L-060), so the size of the loss on a home singer with a shruti box is not established.

## Not established
Accuracy on phone or home recordings. The check script was committed after its run, so check 3's rule has no
commit stamp from before the run.

## Server (step 2, 2026-12-26)
`scripts/beta_server.py`: standard library only, `http://127.0.0.1:8790/`; `--lan` opens it to the home Wi-Fi.
No password and no encryption: home testing only. Uploads are analysed and deleted, also when an upload breaks off
or a conversion fails; nothing is saved. The test page is `scripts/beta_page.html`, in the colours of the project
banner; it loads two fonts from Google Fonts, so the viewing device contacts Google.
Endpoints are in the script's header. ffmpeg is needed for phone formats such as m4a.

**Sa** is measured from a recording of a held Sa (`measure_sa`, also `beta_recognize.py --sa-audio`): the
rules of the Sa listening page (densest cluster within 40 cents, at least 60% of voiced frames, about 1 s),
with interpolated YIN for the pitch.

Checks (`scripts/sandbox_beta_server_checks.py`): all pass. The server's answer equals `beta_recognize.py`
on one seed clip (a training clip, not an accuracy result); 309 s of audio took 60 s. An m4a copy of it
ranked the same raga first. On the test page in a browser, a computer-generated tone went through both steps.

**Sa precision, synthetic tones:** with harmonics, error at most 2.05 cents (6 tones) and 1.98 (25 tones).
On pure sine tones it reached 5.08 cents, over 3 cents on 10 of 25 (a one-off run, no script). A voice has
harmonics, but the error on a real sung Sa is not established, and shifts of this size can change an
outcome (L-060).

Not tried at the time of the build: a real phone, a real voice, or `--lan` (see the first home take below).
Accuracy on home recordings is not established.

**One held note can get a raga name (observed):** on the test page, a computer-generated tone a fifth above the Sa
was answered "Mohanam". The scoring has no check that the input is a melody. One occurrence; not studied.
**Update 2027-01-01:** a take with fewer than 3 different steady notes is now refused (a definition, not a tuned figure), so held notes are no longer named.
Glides and random notes still pass. Analysis is about 8 times faster with identical pitch (`scripts/fast_pyin.py`), and the page says it knows only seven ragas.
**Update 2027-01-02:** the page asks "Is your raga one of these seven?" before it analyses a song (work plan 1.4). "I don't know" shows a stronger warning, before and with the result; "No" stops the analysis. Reason, measured on 204 recordings of 17
ragas it was never taught: this beta (v1.4) names 38 to 49% of them, depending on the length of the take (`OUTSIDE_RAGAS_DRAFT.md` section 6). That test left out this page's refusal of takes with fewer than 3 steady notes; of the takes that pass it, 27 of 46, 64 of 118 and 73 of 196 are named. Tried in a browser at phone width; the step from an uploaded song to the shown result was tried there with a stand-in answer only,
while the server itself passes all its checks. The command line (`beta_recognize.py`) does not ask. The beta stays on v1.4 (researcher, 2027-01-02).

The same v1.4.0 models were tested on 62 unseen recordings with published pitch and Sa (`UNSEEN_TEST.md`). That
test did not use this audio path or `measure_sa`.

## First home take (2026-12-28): inconclusive
The researcher used the page from a phone over `--lan` and sang Mohanam: "not sure", Sa shown as G, closest Saveri.
Two recordings were then copied to `pcd_results/home_takes/` (local, not committed; one-off analysis, no script
in the repository). The held-Sa file measures 116 Hz (A#), so it is not the one behind the page's G.

- With Sa = G (the singer's stated shruti) the song is **named Kalyani**, with 28% of gated frames within
  40 cents of Mohanam's notes (the nine research Mohanam clips: 58 to 86%). With Sa 40 to 50 cents below G it
  answers "not sure, closest Saveri", as the page did.
- A diagnostic fit that assumes Mohanam puts Sa near 181 Hz (58%); there Mohanam ranks first, still "not sure".
  This fit is circular and proves nothing about the true Sa.

*Interpretation:* the Sa given does not match the song. Whether that is the measurement, the shruti or drift is
not established. Next take: shruti at G on earphones, Sa and song in one recording.

## Second home take (2026-12-28): Sa right, answer wrong
New recordings, same folder and method (the first pair was replaced). The held Sa measures 193.7 Hz (G, 21 cents
below A = 440).

- The song, sung as Mohanam, is **named Saveri** (margin 0.0014), Mohanam second. 40% of gated frames are within
  40 cents of Mohanam's notes (research Mohanam clips: 58 to 86%).
- The answer is fragile: moving Sa by 10 to 30 cents gives Saveri or Mohanam, named or "not sure".
- A fit that assumes Mohanam puts Sa 75 cents below G (57%, then named Mohanam). Circular. Held notes show no
  consistent offset from G (agreement 0.30), so a flat or drifting pitch is **not established**.

*Cause not established:* the singing, its gamakas, the phone recording and the recogniser are not yet separated.
Next take: the arohanam and avarohanam, slow and plain, with the drone on earphones.

## Scale take (2026-12-28): notes heard cleanly, Sa 30 cents off the scale
Mohanam scale, plain notes, scored with the earlier held-Sa file (not re-recorded; it was made 8 minutes before).

- Held notes sit steadily on Mohanam's notes, about 30 cents above that Sa. With the file's Sa: 57% on notes, "not
  sure". With Sa raised 30 cents (from the scale's own S): 82%, Mohanam first, still "not sure" (margin 0.0001 over
  Shankarabharanam). The same 30 cents does **not** help the varnam (27%, Saveri).
- **The scale was not sung by the researcher** (stated 2026-12-28): it is a YouTube clip, recorded by the phone while
  played twice. The held Sa is the researcher's own voice.

*Interpretation:* the phone recording and pitch tracking carried plain notes from a played clip cleanly. The 30 cents
is the difference between the clip's Sa and the researcher's held note, two different sources, so it says nothing
about whether a singer's separate Sa recording drifts from their own singing. A singer's plain scale is still
untested. A plain scale need not be named even when heard correctly, since the models are built from performances.

**2027-01-01, a one-off look at the scale take** (not in a script): the ratio rule of `BETTER_SCORES.md` section 9 answers UNKNOWN for it, with the held Sa and with Sa 30 cents either side. One played clip, so an anecdote. The
two earlier sung takes were replaced and cannot be tried.

## Phone and screen-reader audit of the page (2027-01-02, work plan 4.3)
Checked in the built-in browser at phone width (375 x 812) and by reading the page's accessibility tree and code. **No real phone and no real screen reader was used;** that still needs a person.

| Found | Status |
|---|---|
| The seconds counter sat in a live region rebuilt every second, so a screen reader would read "Listening, 12 s" each second | Fixed: "Listening" is announced once, the seconds change silently |
| No main heading and no main landmark to jump to | Fixed |
| Outline of the upload circles and answer boxes too faint (2.5 : 1; 3 : 1 is the usual minimum for controls) | Fixed: 3.8 : 1 |
| Text contrast: body 8.0, small note 5.5, red 8.1, button 9.0 to 1 (4.5 needed) | Good |
| Touch targets: smallest 110 x 124 and 327 x 54 pixels; no sideways scrolling, also with text at 200% | Good |
| Keyboard: answers, file buttons and main button are native controls with a visible focus ring; movement stops when the device asks for reduced motion | Good, by reading the code |
| Two controls are both announced as "Choose a recording", each with its heading in front ("First, your Sa ...") | Acceptable |
| A greyed-out "Find the raga" does not say what is missing | Open: a line such as "Still needed: your Sa" would help |
| Fonts come from Google, so the page contacts Google and looks plainer offline | Open, known |
| Recording inside the page needs a secure (https) address, so the singer records in another app and picks the file | Open, known |
| The page is in English only | Open |

## Upload to answer with real audio, and the three-note guard (2027-01-02)
Script: `scripts/sandbox_beta_real_audio.py`.

**Upload to answer.** The two phone recordings (m4a) in `pcd_results/home_takes/` went through the running server with the requests the page makes: held Sa measured (193.7 Hz, G), song analysed (58 s in 1.6 s), answer "not sure", equal to the answer without the server. The song is the played scale clip described above, not
a singer, so this tests the path, not accuracy. *Not covered:* choosing a file in the browser itself, which needed an approval at the computer.

**The guard refuses too much real singing (observed).** Share of takes cut from our own recordings that are refused only for having fewer than 3 steady notes:

| | 30 s takes | 60 s takes |
|---|---|---|
| The 69 clips | 178 of 742 (24%) | 29 of 365 (8%) |
| The 25 new recordings | 60 of 279 (22%) | 6 of 138 (4%) |

None was refused for too little singing. These are trained singers with many ornaments, so few notes stay on one 10-cent step; plain home singing may pass more often, and no home singer was tested. The guard was added to stop held notes from getting a raga name, and it does.
**Not changed.** Options for the researcher: keep it and ask for at least a minute; or count a note as steady within a wider band than one 10-cent step, which needs a rule and a check that held notes are still refused.

## A wider band for the three-note check (rule written 2027-01-02, before any refusal was counted with it)
**Decided by the researcher:** widen the band per note; a single held note must still be refused; no clear target for the share of refusals was set.
- **Old:** a note is held if 5 frames in a row (0.12 s) sit on the same 10-cent step; notes are told apart by rounding to semitones.
- **New:** 5 frames in a row may spread over a **band** of cents. Two notes count as different only if they lie at least **75 cents** apart (three quarters of a semitone), so a note that wavers across a border between semitones stays one.
  To look like three notes, one held note must wander over more than 150 cents.
- **The band is set from held notes alone:** the widest of 10, 20, 30, 40, 50 and 60 cents that refuses **every** imitated held note and the real held Sa in `home_takes`. Script: `scripts/sandbox_beta_notes.py held`. Imitated: 30 s, a new breath every 4 s, at 20 places within a semitone,
  vibrato of up to 50 cents either way at 4 to 7 per second, slow wander of up to 20 cents (standard deviation), each breath starting up to 200 cents too low and rising within 0.1 to 0.5 s.
- Then the refusals of real singing are counted once (`sandbox_beta_real_audio.py guard`) and reported as they are.
- Only this check changes. Scoring, its steady notes (`s72_features.py`) and the margins do not.

**First result: no band passes** (`held`, commit `da7f526`). Of 3,600 imitated held notes, 126 pass as three notes even at 10 cents, most of them because the slide up at the start of a breath is counted as notes; the real held Sa counts as three from 40 cents. The old check also lets 29 through. So a wider band alone cannot do what was asked.

**Second rule, written after that result and still before any refusal of real singing was counted:** a slide is short, so a note must also be held long enough.
- **Band: 50 cents** (25 either way, the drift the stability gate itself allows). 75 cents apart as before.
- **Share:** a note counts only if steady stretches within 37.5 cents of it make up a given share of all kept frames. The share is the smallest whole percent that refuses **every** imitated held note and the real held Sa. It is then tried on imitated held notes drawn anew (another seed); what passes there is reported.

**Second result: refuses held notes, but also most real singing.** A share of 7% refused every held note, also with another seed. It then refused 56% of 30 s and 52% of 60 s takes of the 69 clips (72 and 65% of the 25). Dropped. Ornamented singing rarely rests on any one note.

**Third rule, in use. Written after those refusals were seen,** so the percentages below describe it and do not test it. The question is turned round: is nearly the whole take one or two held notes?
- A note is a region of **200 cents**, so a held note stays one note even when it wavers by a semitone either way. The notes of a take are the fewest regions that hold **92%** of its kept frames; under 3, no name.
- **92% comes from the held notes:** each of the 3,600 had at least 92.5% of itself in one region. It was chosen after a look at real takes with 75 to 90%.

| Refused only by this check | 30 s: old | 30 s: now | 60 s: old | 60 s: now |
|---|---|---|---|---|
| The 69 clips | 178 of 742 (24%) | 30 (4%) | 29 of 365 (8%) | 8 (2%) |
| The 25 new recordings | 60 of 279 (22%) | 17 (6%) | 6 of 138 (4%) | 4 (3%) |

- **Held notes:** all 3,600 refused, and another 3,600 drawn anew (old check: 29 and 27 slipped through). Two held notes in one take: all 1,800 pairs refused, twice. The real held Sa, sent as a song through the running server, is refused.
- **Some takes changed the other way:** 32 that passed before are now refused (13 + 7 of the 69 clips, 9 + 3 of the 25).
- **More answers also means more wrong ones:** of the 246 takes now let through, scored with models that contain the 69 clips, 147 get the right name, 18 a wrong one and 81 none. The 69 clips are in the models, so this is not accuracy.
- **Nothing else changed:** every take that passes gets the same raga and margin as before; leave-one-out is still 32 / 8 / 29; the phone recording gets the same "not sure".
- The page now asks for **at least a minute** of singing; until now it named only the upper limit.
- *Limits:* imitated held notes, one real one, and trained singers. No home singer was tested. Passing the check still does not show that the input is a raga.

**Limits found in a review the same day:**
- **The check counts regions, not notes.** Notes that lie close together share a region: a take on Sa, Ri2 and Ga3 alone counts as 2 and is refused, although it has three notes (the old check let it pass). A take has to spread over more than about four semitones. The unit test for three notes had been changed to wider notes; the Sa-Ri-Ga case is back in it, with its true result.
- The refusal now says that the take stays within a narrow range, not that it holds one or two notes.
- The second draw of held notes was on screen before 92% was chosen. A third draw made afterwards: 3,600 of 3,600 refused, least share in one region 93.2%.
