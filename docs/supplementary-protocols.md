# Supplementary spatial protocols (version 2, for final check; not run)

Status: **neither protocol below has been run.** Execution waits for a final check of this text. The
primary result (k=4, box coverage 0.5) and all primary outputs are unchanged and are not
overwritten. All new results are saved in new, separate locations. Both protocols are supplementary
and retrospective. Nothing here is held-out predictive validation.

## Common definitions

- **Key:** `(match_id, corner_event_id)`.
- **Eligible set E80:** corners with status `ok` at box coverage 0.8 and at least 5 visible players
  (581 corners; membership in `docs/spatial-results/membership/setup_summary_k4_cov0.8.csv`).
- **Vector:** the existing 18-number setup vector (`features.py::vector`): attackers in zones z1-z9,
  then defenders in zones z1-z9, from the mirrored frame. The **corner taker** and all **keepers**
  (either team) are excluded from these counts, as in `features.py`; keepers are reported separately.
  Players outside the nine box zones are not counted. This protocol adds no exclusion of its own.
- **Clustering:** the existing deterministic k-means (`cluster.py::kmeans`, farthest-point
  initialisation, at most 100 iterations), ordinary Euclidean distance. A point equidistant from two
  centres goes to the lower cluster index.
- **Stability:** the existing `cluster.py::stability` (10 runs, 80% subsamples, `seed=0`, run i uses
  `random.Random(i)`); requires n >= 10k.
- **Collapsed fit:** a fit with fewer than k non-empty clusters. It is reported as "collapsed" with
  the cluster sizes, and its stability and silhouette are "unavailable".
- **Numerical ties:** all scores are computed in double precision with points processed in key order
  and compared after rounding to 6 decimals. Equal rounded scores are a tie.
- **Output:** each analysis writes to its own new folder with a JSON report and CSV tables, plus
  SHA-256 hashes of inputs and outputs. No primary or earlier-run output is rewritten.

## Protocol A: normalized-feature sensitivity (Option A)

Purpose: check whether the k=4 clusters persist when each corner's 18 counts are expressed as shares
of their own total. It is a **sensitivity to observed-player totals. It cannot establish that
spatially selective camera missingness is controlled**: it does not model which players were outside
the camera view or where.

1. **Population.** E80 only. The comparison is made on the same 80%-coverage corners (not against the
   0.5 primary), so normalization is not mixed with eligibility changes.
2. **Total.** `T` is the sum of the joint 18 counts, i.e. the outfield players, excluding the taker,
   inside the nine box zones. It is not the number of all visible players.
3. **Zero totals.** Corners with `T = 0` cannot be normalized. They are removed from both fits, their
   keys are listed and their number is reported, so that both fits use identical keys.
4. **Normalized vector.** `share_j = count_j / T` for all 18 counts (joint total, not per side). No
   other scaling.
5. **Count-based comparator.** The existing count-based k=4 fit on exactly the same keys, same
   algorithm. As a reproducibility check, its agreement (ARI) with the stored 0.8 labels on those keys
   is also reported.
6. **Normalized fit.** k=4, same algorithm and stability procedure, on the share vectors.
7. **Reported:** n, cluster sizes and stability for both fits; the adjusted Rand index between the two
   label sets on the identical keys (invariant to label naming, so no label matching).
8. **Visible-player terciles.** The tercile variable is `visible_players` from `setup_summary.csv`
   (the quantity used in the descriptive check); the same table is also given for `T`. Sort the
   values; with n keys, `q1` is the value at 1-based position `ceil(n/3)` and `q2` at `ceil(2n/3)`.
   Low: value <= q1; middle: q1 < value <= q2; high: value > q2. Equal values stay in the same
   tercile, so sizes can differ and are reported. If q1 = q2, the middle tercile is empty and its
   cells are "unavailable (empty tercile)".
9. **Tables:** cluster-by-tercile counts for both the count-based and the normalized labels.
10. **Unavailable cases:** n < 40 (10k), a collapsed fit, or an undefined ARI (both sets of labels
    contain only one cluster) are reported as "unavailable" with the reason, with no substitute value.
11. **Label:** the result is described only as sensitivity to observed-player totals.

## Protocol B: supplementary k=2-8 selection (train/validation, test locked)

Purpose: report how train stability and validation separation vary with k. The primary k stays 4.

1. **Match population.** E80 corners. Per competition (identified by `competition_id` and `season_id`:
   World Cup 2022, Euro 2024), the matches that contain at least one E80 corner. Matches without an
   eligible corner do not take part in the split.
2. **Order.** Matches are ordered by `(match_date, match_id)`; `match_date` is a column of the
   corner table and `match_id` breaks ties.
3. **Rounding.** With n matches in the competition (integer arithmetic):
   `n_train = floor((6n + 5) / 10)` and `n_val = floor((2n + 5) / 10)` (round half up of 0.6n and
   0.2n); `n_test = n - n_train - n_val`. The first `n_train` matches are train, the next `n_val`
   are validation, the rest are test. A match is never split.
4. **Split file.** The match lists and corner counts per partition are written to a split file with
   its SHA-256 before any scoring, and are not changed afterwards.
5. **Joint-feature pooling.** The 18-number vectors of the train matches of both competitions are
   concatenated (ordered by competition_id, season_id, match_date, match_id, corner_event_id) and
   used for one fit per k. The same is done for the validation matches. No per-competition fits and
   no feature scaling.
6. **Fit.** For each k = 2..8, k-means on the pooled train vectors only.
7. **Train stability.** The existing function on the train vectors. It is "unavailable" if the
   train n < 10k, if the fit collapsed, or if the function returns no value for the k.
8. **Validation separation.** Assign each validation point to its nearest train centre (ties to the
   lower index). Compute the ordinary pairwise Euclidean silhouette over the validation points: for
   point i in cluster C, `a(i)` is the mean distance to the other points of C, `b(i)` is the smallest
   mean distance to the points of any other non-empty cluster, and `s(i) = (b(i) - a(i)) / max(a(i),
   b(i))`; `s(i) = 0` when C has one point or `max(a, b) = 0`. The score is the mean of `s(i)`.
   Train centres that receive no validation point are ignored (the number of non-empty clusters is
   reported). If the validation points fall in fewer than 2 clusters, the silhouette is "unavailable".
9. **Selection rule (fixed in advance).** Among k with train stability >= 0.6 and an available
   validation silhouette, select the highest silhouette; ties after rounding go to the smaller k. If no
   k qualifies, report that and stop.
10. **Test partition.** Not assigned, scored or read for selection or reporting.
11. **Final-fit policy.** The selected k is reported with its train-only fit. No refit on train plus
    validation, or on test, is done under this protocol, and the primary k=4 result is not replaced
    or relabelled.
12. **Reported:** all seven rows (k, train n, cluster sizes, train stability, validation n,
    non-empty validation clusters, silhouette, or "unavailable" with the reason), not only the
    selected one. Labelled supplementary and retrospective.

## Approval

Not approved. Execution requires agreement on this text, then a separate PR that adds the scripts, tests
and outputs in new locations.