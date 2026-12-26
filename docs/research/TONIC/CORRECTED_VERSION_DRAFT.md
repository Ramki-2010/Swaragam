# Dataset version v1.4.0: definition

Drafted 2026-12-24. **Definition, name and build approved by the researcher 2026-12-26.** v1.3.2 stays
canonical: v1.4.0 sits beside it and replaces nothing.

| Item | Proposal |
|---|---|
| Clips | The 69 clips of `docs/benchmark/manifest_next.csv`, unchanged |
| Sa | The drone value for every settled clip (`DRONE_METHOD.md`), so one method and no third-party values in the repository. `Kannanai Paadu Maname` is not settled by the drone and uses its outside value, which the drone also points to. `Kalyani_clean_3` uses the researcher's sung value, set 2026-12-26 (`DRONE_METHOD.md` s.6) |
| Gate | The repaired gate (`gate_repaired` in `scripts/sandbox_tonic_common.py`), because the present one keeps silence as Sa (BUG-021), not because of any score |
| Pitch track | Stored `f0`, unchanged; only Sa, gating, PCD and dyads are recomputed |
| Feature version | A new stamp, not v1.2 (L-058) |
| Scoring | Unchanged: weights, margins, IDF x Variance (ADR-005) |
| Name | `v1.4.0`; feature stamp `v1.4` |

**This is not exactly what was tested.** Arm T3 used outside values for the 44 clips and drone values for 24.
The two differ by at most 9 cents, but the build must report its own figures and not reuse T3's.

**Needed before it can replace v1.3.2:** an ADR, a decision on whether the UNKNOWN margins are
re-calibrated (a separate pre-registration, never on this result), and a fix for `recognize_raga()`, which has
no source of correct Sa for new audio (BUG-020, BUG-022).

## Build and scoring rules (2026-12-26, before the build)
- Build: `scripts/build_dataset_v140.py`, into `pcd_results/features_v14/` (local) and
  `docs/benchmark/manifest_v140.csv`. The manifest names the source of each Sa, not its value (ADR-022).
- The repaired gate is computed twice, vectorised and as a plain loop; they must agree on every frame.
- Scoring: `scripts/sandbox_dataset_v140_loo.py`, once, with the manifest SHA-256 pinned. Leave-one-out, and
  the same with the held-out clip's song also left out of training. Weights and margins unchanged.
- Controls in the same run: `features_next` must give 25/12/32 and `features_v12` must be unchanged.
- **No pass mark.** The version is valid if the integrity checks pass, whatever the score. No setting changes afterwards.
- Exploratory, as in `PRE_REGISTRATION.md` sections 5 and 7: Sa is supplied, the clips are heavily inspected.
