# Corrected dataset version: definition (DRAFT, not built, not authorised)

Drafted 2026-12-24 for the researcher to approve, change and name. v1.3.2 stays canonical meanwhile.

| Item | Proposal |
|---|---|
| Clips | The 69 clips of `docs/benchmark/manifest_next.csv`, unchanged |
| Sa | The drone value for every settled clip (`DRONE_METHOD.md`), so one method and no third-party values in the repository. `Kannanai Paadu Maname` is not settled by the drone and uses its outside value, which the drone also points to. `Kalyani_clean_3` uses the researcher's ear value, or is left out |
| Gate | The repaired gate (`gate_repaired` in `scripts/sandbox_tonic_common.py`), because the present one keeps silence as Sa (BUG-021), not because of any score |
| Pitch track | Stored `f0`, unchanged; only Sa, gating, PCD and dyads are recomputed |
| Feature version | A new stamp, not v1.2 (L-058) |
| Scoring | Unchanged: weights, margins, IDF x Variance (ADR-005) |
| Suggested name | `v1.4.0`; the researcher's choice |

**This is not exactly what was tested.** Arm T3 used outside values for the 44 clips and drone values for 24.
The two differ by at most 9 cents, but the build must report its own figures and not reuse T3's.

**Needed before the build:** the ear value for `Kalyani_clean_3`; the researcher's approval of this table;
the name. **Needed before it can replace v1.3.2:** an ADR, a decision on whether the UNKNOWN margins are
re-calibrated (a separate pre-registration, never on this result), and a fix for `recognize_raga()`, which has
no source of correct Sa for new audio (BUG-020, BUG-022).
