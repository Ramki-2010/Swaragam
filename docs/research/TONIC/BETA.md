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

Not tried: a real phone, a real voice, or `--lan`. Accuracy on home recordings is not established.

**One held note can get a raga name (observed):** on the test page, a computer-generated tone a fifth above the Sa
was answered "Mohanam". The scoring has no check that the input is a melody. One occurrence; not studied.

The same v1.4.0 models were tested on 62 unseen recordings with published pitch and Sa (`UNSEEN_TEST.md`). That
test did not use this audio path or `measure_sa`.
