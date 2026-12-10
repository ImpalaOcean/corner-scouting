# Supplementary spatial results (protocol v4)

**Status:** supplied supplementary and retrospective execution evidence, referring to the recorded protocol
`docs/supplementary-protocols.md` v4 (PR #35, commit `409457a3dd949f5ba757f0bb22a7a02456776c88`) with the code at
commit `e5cb0531deef632aa8eda141fe2dad284aea5d03` (branch `feat/supplementary-analyses`). The primary
result (k=4, box coverage 0.5) and all primary outputs are unchanged. Nothing here is held-out predictive
validation. B did not use test vectors for fitting/selection or cluster scoring;
the historical loader nevertheless decoded their counts. A uses all E80 corners.
No approval or independently timestamped execution freeze is established by the
inspected #35/#36 comments/reviews. Commands, input hashes and output hashes
are in `docs/supplementary-results/receipts.txt`.

## Inputs and population

- 581 eligible corners (box coverage 0.8, at least 5 visible players) from
  `docs/spatial-results/membership/setup_summary_k4_cov0.8.csv` (added by PR #34, see receipts) and the corner table
  `outputs/utkarsh-corners/corner_summary.csv`. SHA-256 values are in the receipts.
- **Reproduction check:** the count-based k=4 refit on all 581 corners reproduced the stored `cluster_id` values
  exactly (ARI 1.0), so execution continued.
- No corner had a zero total, so none was removed; the normalized and count-based fits use the same 581 keys.
- No unavailable or degenerate case occurred: no fit collapsed, no stability or silhouette was unavailable, and
  no tercile was empty.

## Protocol A: normalized-feature sensitivity

The 18 counts were divided by their joint total `T` (outfield players, excluding the taker, inside the nine box
zones) and clustered with the same k=4 procedure. This is a **sensitivity to observed-player totals. It cannot
establish that spatially selective camera missingness is controlled.**

| Fit | Cluster sizes | Stability (mean ARI, 10 subsamples) |
|---|---|---:|
| Count-based, 0.8 coverage | 233 / 158 / 106 / 84 | 0.907 |
| Normalized shares, 0.8 coverage | 220 / 173 / 110 / 78 | 0.8009 |

Adjusted Rand index between the normalized and count-based labels on the identical 581 corners: **0.6332**.
Cluster numbers are matched by size only for display; ARI does not depend on label names.

Tercile cut points (protocol: values at positions ceil(n/3), ceil(2n/3)): visible players q1 = 19, q2 = 20
(sizes low 295, middle 231, high 55, because equal values stay together); total `T` q1 = 14, q2 = 15
(sizes low 252, middle 154, high 175).

Cluster composition by `T` tercile, count-based labels (share of the cluster in the low tercile ranges from
25.0% to 64.2%):

| Cluster | n | low | middle | high | low share |
|---:|---:|---:|---:|---:|---:|
| 0 | 233 | 88 | 67 | 78 | 37.8% |
| 1 | 158 | 75 | 38 | 45 | 47.5% |
| 2 | 106 | 68 | 20 | 18 | 64.2% |
| 3 | 84 | 21 | 29 | 34 | 25.0% |

Normalized labels (low share ranges from 30.8% to 59.1%):

| Cluster | n | low | middle | high | low share |
|---:|---:|---:|---:|---:|---:|
| 0 | 220 | 81 | 63 | 76 | 36.8% |
| 1 | 173 | 82 | 46 | 45 | 47.4% |
| 2 | 110 | 65 | 19 | 26 | 59.1% |
| 3 | 78 | 24 | 26 | 28 | 30.8% |

Cluster composition by visible-player tercile, count-based labels (low share ranges from
44.0% to 62.3%):

| Cluster | n | low | middle | high | low share |
|---:|---:|---:|---:|---:|---:|
| 0 | 233 | 110 | 96 | 27 | 47.2% |
| 1 | 158 | 82 | 62 | 14 | 51.9% |
| 2 | 106 | 66 | 36 | 4 | 62.3% |
| 3 | 84 | 37 | 37 | 10 | 44.0% |

Normalized labels (low share ranges from 45.0% to 59.1%):

| Cluster | n | low | middle | high | low share |
|---:|---:|---:|---:|---:|---:|
| 0 | 220 | 99 | 95 | 26 | 45.0% |
| 1 | 173 | 93 | 65 | 15 | 53.8% |
| 2 | 110 | 65 | 38 | 7 | 59.1% |
| 3 | 78 | 38 | 33 | 7 | 48.7% |

Reading these tables: the clusters differ in how many observed players they contain, and that difference is
smaller but still present after normalization. The ARI of 0.6332 shows that a substantial part of the grouping
changes when counts become shares. These are descriptive comparisons on one tournament pair; no significance
test or causal claim is made.

## Protocol B: supplementary k = 2 to 8 selection

Partition (per competition, chronological, whole matches; 113 matches had at least one eligible corner):

| Partition | Matches | Corners |
|---|---:|---:|
| Train | 68 | 348 |
| Validation | 22 | 115 |
| Test (locked) | 23 | 118 |

The split file hash was identical in the split-only run and the full run (`34e0e6fb661a50c6c844ecfff57d34b81825f5482636c25ee602406f0ee89d38`).

All seven candidates (train fit only; silhouette on validation corners assigned to train centres):

| k | Train cluster sizes | Train stability | Validation clusters | Validation silhouette | Qualifies (stability >= 0.6) |
|---:|---|---:|---:|---:|---|
| 2 | 194 / 154 | 0.8888 | 2 | 0.261042 | yes |
| 3 | 156 / 113 / 79 | 0.8407 | 3 | 0.215667 | yes |
| 4 | 122 / 109 / 75 / 42 | 0.8378 | 4 | 0.188363 | yes |
| 5 | 109 / 102 / 49 / 46 / 42 | 0.7142 | 5 | 0.164327 | yes |
| 6 | 106 / 100 / 46 / 42 / 39 / 15 | 0.6186 | 6 | 0.172406 | yes |
| 7 | 86 / 76 / 68 / 37 / 36 / 31 / 14 | 0.5649 | 7 | 0.157052 | no |
| 8 | 88 / 62 / 43 / 41 / 37 / 31 / 31 / 15 | 0.5893 | 8 | 0.136796 | no |

Under the rule recorded in v4 (highest validation silhouette among k with train stability >= 0.6, ties to the smaller
k) the selected value is **k = 2**. All silhouette values are low (at most 0.26), which indicates weak separation
of the validation corners at every k, and the selection is a retrospective summary on small samples. The primary
result stays at k = 4 and is not replaced or relabelled; this supplementary result does not by itself show
that k = 4 or k = 2 is the correct number of corner setups.

## Limitations

- Retrospective and descriptive: fits use two tournaments (113 matches with eligible corners) and the conclusions
  describe these data only.
- Normalization addresses observed-player totals, not which regions of the pitch the camera missed.
- Train, validation and test partitions come from the same two competitions, so the partition is a retrospective
  design and not independent external validation.
- B excludes the test partition (118 corners) from fitting, selection and cluster
  scoring. The historical loader parsed its feature counts; literal unreadness is
  not established, and A fits on all E80 corners.

## Files

`docs/supplementary-results/` holds `normalized-sensitivity/` (report, per-corner labels and terciles,
cluster-by-tercile table, zero-total list, hashes), `k-selection/` (report, `k_table.csv`, `splits.csv`, hashes),
`k-selection-split-only/` (the split-only run) and `receipts.txt`.

## Closeout clarification (December 10, 2026)

Utkarsh's saved results and execution receipts are unchanged. The referenced
`e5cb053` revision exists and matches the submitted scripts, but authentic code
identity alone does not independently establish when commands ran or who approved
them. See [the protocol](supplementary-protocols.md) in #35 for the recorded
chronology. The missing approval and split-run ordering cannot be repaired by a
later wording change.

Diego's separate closeout patch fixes unavailable-result CLI formatting, handles
empty eligible populations, and decodes B's numeric feature fields only after
train/validation filtering. These are post-execution changes. The saved results
were not rerun with that patch and must keep their original code revision. The
fitting algorithm, selection rule, primary outputs and numerical tables above
are unchanged.

The recorded raw-byte hashes match the Windows/CRLF checkout. Git's LF-normalized
artifact bytes have different hashes. Use the read-only verifier, for each of the
three output receipt files, for example:

```sh
python -m src.setups.supplementary_receipts --receipt docs/supplementary-results/normalized-sensitivity/hashes.txt
```

The command returns success only for exact-byte matches. `newline_equivalent_only`
is a separate incomplete-verification status, not permission to replace a receipt.
Its canonical-LF fingerprints are newly computed comparison aids, not historical
execution hashes. Preserve original archives/receipts; obtain exact source bytes
or explicitly document checkout conversion when sharing evidence.

The membership input is accessible from #34 and matches its recorded raw hash.
The original `outputs/utkarsh-corners/corner_summary.csv` path is not locally
available. Its recorded SHA-256 is
`9d6229d8bd1781821cd54cbe9aa14e4f3c1e755bc62272a8c288ed543c5e1ea9`
and the corresponding representation is recoverable: on December 10 the frozen
primary CSV (`343938466196c8ad377d05eeafd0f9726ac70d269329f4fb853e9b5ac6bec0b7`)
was parsed and reserialized in memory with only `short_limit` changed from `15`
to `15.0`, preserving CSV column/row order, BOM and CRLF. The resulting 1,083-row,
682,543-byte buffer matches that recorded hash exactly, corroborating #34's
`hash-comparison.txt`. This independently checks the formatting explanation and
recoverable byte identity; it does not establish the original writer version or
prove which bytes the historical process actually opened. No recovered file was
written and no extraction, fitting or other scientific calculation was rerun.
Authentic execution logs/approval remain unavailable; no retrospective approval
is implied.
