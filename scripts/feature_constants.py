"""Single source of truth for the feature-cache schema version.

FEATURE_VERSION is stamped into every .npz by extract_pitch_batch_v12.py and
checked by every consumer (aggregate_all_v12.py, sandbox_q001a_*). Bump it ONCE
here when the extracted feature format changes; all readers follow automatically.
Prevents the three-copy drift that silently breaks cache lookup (ADR-015).
"""

FEATURE_VERSION = "v1.2"

# Dataset version v1.4.0 only (correct Sa, repaired gate; scripts/build_dataset_v140.py).
# Production extraction, recognition and the v1.3.2 baseline still use FEATURE_VERSION above.
FEATURE_VERSION_V140 = "v1.4"
