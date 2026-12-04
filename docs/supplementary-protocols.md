# Supplementary spatial protocols (draft, not approved for execution)

Status: **neither protocol below is approved or run.** The primary result (k=4, box coverage 0.5)
is unchanged. Both protocols are supplementary and retrospective. Nothing here is held-out
predictive validation. Details were checked against `src/setups/features.py` and the corner-table columns.

## Common definitions

- **Key:** `(match_id, corner_event_id)`.
- **Eligible set E80:** corners with status `ok` at box coverage 0.8 and at least 5 visible players
  (581 corners; membership in `docs/spatial-results/membership/setup_summary_k4_cov0.8.csv`).
- **Vector:** the existing 18-number setup vector (`features.py::vector`): attackers in zones
  z1-z9, then defenders in zones z1-z9, from the mirrored frame. The **corner taker** and all
  **keepers** (either team) are excluded from these counts, as in `features.py`; keepers are
  reported separately. Players outside the penalty-box zones are not counted either. This protocol adds
  no exclusion of its own.
- **Clustering:** the existing deterministic k-means (`cluster.py::kmeans`, farthest-point
  initialisation, max 100 iterations), ordinary Euclidean distance, nearest-centre ties go to the
  lowest cluster index.
- **Stability:** the existing `cluster.py::stability` (10 runs, 80% subsamples, `seed=0`, run i uses
  `random.Random(i)`), minimum n >= 10k as in the pipeline.
- **Scores** are compared after rounding to 6 decimals; exact equality after rounding is a tie.

## Protocol A: normalization sensitivity (visible-player totals)

Purpose: check whether the k=4 clusters persist when each corner's counts are expressed as shares
of its observed-player total. This is a **sensitivity to observed-player totals, not proof of
camera-visibility control**: it does not model which players were outside the camera view.

1. **Counts and total.** For each key in E80, take the 18 counts and their sum
   `T` (the joint total of all 18 counts). `T` is therefore the number of outfield players, excluding
   the taker, standing inside the nine box zones. It is not the number of all visible players.
2. **Zero totals.** Corners with `T = 0` cannot be normalized. They are removed from this analysis,
   their keys are listed in the output, and their number is reported. They are also removed from the
   comparator below (identical keys).
3. **Normalized vectors.** `share_j = count_j / T` for the 18 counts. No other scaling.
4. **Comparator (count-based, 80%).** Refit the existing count-based k=4 on exactly the same keys
   remaining after step 2, with the same algorithm. Also report agreement of this refit with the stored
   0.8 labels on those keys, as a reproducibility check.
5. **Normalized fit.** k=4 on the share vectors with the same algorithm and stability procedure.
6. **Reported:** n, cluster sizes and stability for both fits; adjusted Rand index (ARI) between the
   two label sets on the identical keys (ARI is invariant to label naming, so no label matching is used).
7. **Terciles of T.** Sort the analysis keys by T. With n keys, `q1` is the value at sorted position
   `ceil(n/3)` and `q2` at `ceil(2n/3)` (1-based). Low: `T <= q1`; middle: `q1 < T <= q2`; high:
   `T > q2`. Equal totals stay in the same tercile, so sizes may differ; sizes are reported.
8. **Tables:** cluster-by-tercile counts for both the count-based and the normalized labels.
9. **Unavailable cases:** if n < 40 (10k for k=4), a fit has fewer than 2 non-empty clusters, or a
   tercile is empty, the affected quantity is reported as "unavailable" with the reason. No substitute
   is computed.
10. **Interpretation limit:** a high ARI means the grouping does not depend on the observed-player
    total as a count; a low ARI means it does. Neither shows that camera visibility is controlled.

## Protocol B: supplementary k=2-8 selection (train/validation, test locked)

Purpose: report how stability and validation separation vary with k. The primary k stays 4.

1. **Eligible keys:** E80.
2. **Exact match splits.** Per competition (identified by `competition_id` and `season_id`: World Cup 2022, Euro 2024), take the matches that have at
   least one eligible corner and order them by `(match_date, match_id)` (column `match_date` in the corner table), using
   match_id as the tiebreak. With n matches: `n_train = round_half_up(0.6 n)`, `n_val = round_half_up(0.2 n)`, and the
   remaining matches are test. The first `n_train` matches are train, the next `n_val` are validation.
   A match is never split.
   The resulting match lists are written to a committed split file with its SHA-256 **before** any
   scoring, and the file is not changed afterwards. Train and validation partitions from the two
   competitions are pooled per role.
3. **Fit:** for each k = 2..8, fit k-means on the train partition only.
4. **Train stability:** the existing function on the train partition. If train n < 10k, k is
   unavailable.
5. **Validation separation:** assign each validation corner to the nearest train centre (ties to the
   lowest index). Compute the ordinary Euclidean silhouette over the validation corners with those
   labels, using only validation points for distances. A point in a singleton cluster scores 0. If the
   validation points fall in fewer than 2 clusters, or the validation partition has fewer than 2
   points, the silhouette for that k is unavailable.
6. **Selection rule (fixed in advance):** among k with train stability >= 0.6 and an available
   silhouette, select the highest validation silhouette; ties (after rounding) go to the smaller k. If
   no k qualifies, report that and stop.
7. **Test partition:** not assigned, scored or read for selection or reporting. Any later use is a
   separate agreed step.
8. **Final-fit policy:** the selected k is reported together with its train-only fit. No refit on
   train + validation or on test is done under this protocol. Centres are not used for any later
   analysis. The primary k=4 result is not replaced or relabelled.
9. **Reported:** all seven rows (k, train n, cluster sizes, train stability, validation silhouette or
   "unavailable"), not only the selected one; labelled supplementary and retrospective.

## Approval

Not approved. Execution requires explicit agreement on both protocols, then a separate PR that adds the
scripts, tests and outputs in new locations. Frozen primary outputs are not touched.