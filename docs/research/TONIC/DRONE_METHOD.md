# Measuring Sa from the drone: method and rules

**Rules fixed 2026-12-24, before the method was applied to any of our 69 clips.**
Script: `scripts/sandbox_tonic_drone.py`. Outputs: `Tonic results/drone/` (gitignored).
Disclosure: on 2026-12-24, during planning, a quick look at steady tones in the 25 clips without an
outside Sa was taken with a different, simpler calculation. No setting below was chosen from it.

## 1. Method (frozen)
- Input: the first 360 s of the **full recording** (mix), not the isolated voice. No raga label is used.
- Profile: the share of 0.74 s frames that have a clear spectral peak in each 10-cent bin, 80-1600 Hz.
- Folded to one octave in three bands (80-200, 200-450, 450-1600 Hz), smoothed by 10 cents, standardised.
- A linear score, learnt from recordings with a known Sa, is evaluated at all 120 possible positions of
  Sa. The best position is Sa (as a pitch class; the octave is not needed). Ridge 0.1, target width 20 cents.
- **Margin** = best score minus the best score more than 50 cents away.

## 2. Development data
171 Saraga recordings (19 concerts) that are not among our clips. Settings were chosen by
concert-held-out checks among 24 combinations, which differed little (84-87% agreement).
- Saraga's values are automatic and not always consistent: in some concerts single recordings sit a fourth or
  fifth away from the rest. The final fit uses only the 139 recordings whose value equals their
  concert's most common one, and leaves out the S Sundar concert (values split 7/4).
- **Result, concert held out:** right (within 50 cents) on 137 of those 139; median error 1.3 cents,
  90% within 8.7. The two misses had margins 0.014 and 0.141. Among 21 odd values the method sided with
  the rest of the concert 15 times and with the odd value 6 times.
- Limit: "right" means agreeing with a value most of the concert shares, not a listener's judgement.

## 3. Rules for our clips (written before measuring them)
1. **Settled** = margin >= 0.20.
2. **Check first on the 44 clips with an outside Sa.** For Saraga clips the fit leaves out that clip's whole
   concert. The 18 varnams come from another dataset and are the stronger test.
3. **Go / no-go:** if at least 95% of the settled known clips are within 50 cents of the outside value,
   the drone value is accepted for settled clips among the 25. Otherwise all 25 go to the listening page.
   S Sundar's clips are reported separately and not counted, because their outside values are in doubt.
4. **Not settled** among the 25: the researcher sets Sa by ear on the listening page, blind to raga,
   file name and computed values.
5. **Ear and drone disagree** (more than 50 cents) on a clip that was not settled: the ear value is used if
   the researcher marked it confident; otherwise the clip is left out and listed. Never guessed.
6. Settled clips where the researcher later hears a different Sa are reopened, not overruled.
7. For the 44, the **outside value stays the reference** in the pre-registered test; a disagreement with
   the drone is listed, not silently replaced.

## 4. Results (2026-12-24, rules above committed first in `4864505`)
- **Known clips:** 40 of 40 settled clips within 50 cents of the outside value (22 Saraga, 18 varnams): **GO**.
  S Sundar's four clips, reported separately: all agree with their outside values too; one is not settled.
- **The 25:** 24 settled. `Kalyani_clean_3` is not (margin 0.164) and goes to the listening page.
- Our stored Sa differs from the drone by more than 50 cents on 17 of the 25 (one of them,
  `Kalyani_clean_2`, sits right at the limit), including all six "clean" Bhairavi clips.
- **Checks not used by the method:** on those 17 the drone value fits the labelled raga's scale better every
  time (median 0.60 against 0.19). Clips matched to one likely singer (LICENCE_PREP s.15) got the same Sa:
  M S Subbulakshmi 190.3 twice, VoxGuru 103.8 twice, Sithara Krishnamoorthy 195.8 three times.
- **Limit:** Saraga's values and this method both read the recording's background, so agreement between
  them is not fully independent. The scale fit is a different kind of evidence.
- **Listening page:** `scripts/sandbox_tonic_listen.py`, `http://127.0.0.1:8765/` while it runs. Five
  recordings: the unsettled clip twice and three known clips.

## 5. How the ear value is given (2026-12-26, before any answer was saved)
The researcher asked to sing Sa instead of choosing a frequency. The page now measures a sung note
(microphone or phone recording), then plays it under the recording as a check; the slider remains as a
fallback. Rules 1 to 7 are unchanged: "It sits right" is the *confident* mark of rule 5. The recording's own
Sa is wanted, not a Sa for the raga. A note is refused if under about 1 s is voiced or less than 60% of it
stays within 40 cents. Tested on 12 synthetic notes: error at most 2.2 cents; silence and a glide were refused.
Not tested: a real voice, or a live microphone. The voice is not stored.

## 6. Ear result (2026-12-26)
Five recordings sung by the researcher, all marked confident; cents from the reference:

| Recording | Take | Reference | Difference |
|---|---|---|---|
| `Kalyani_clean_3` | 1 | drone (not settled) | -18 |
| `Kalyani_clean_3` | 2 | drone (not settled) | -32 |
| varnam 223581 (known) | 1 | outside value | -34 |
| varnam 223600 (known) | 1 | outside value | +8 |
| varnam 223593 (known) | 1 | outside value | -522, near Pa |

- Both takes of `Kalyani_clean_3` are within 50 cents of the drone value and 14 cents apart, so ear and drone
  agree and rule 5 is not needed. **Its Sa is now set.** All 69 clips have one.
- **One of three known clips was sung near Pa**, not Sa. No rule for failed checks was written beforehand. So
  the ear alone is not proof of Sa; here it counts because two methods that can fail differently agree.
