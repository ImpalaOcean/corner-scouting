# Data contract

This document describes the implemented exchange formats, inspected at main
`b94be6f1ee5fef44d1a7c2994e6a98e6077d23ea`. It distinguishes them from the
original proposed `corner_events` table retained below. Documenting the actual
contract does not establish kloppy/lab-schema equivalence or accept a proposal
deviation. Ebtesam owns ingestion, Diego extraction/integration, Utkarsh setups,
Asaad analysis and Mohamed dossiers; original implementation credits are preserved.

## Implemented handoff

1. [Ingestion](../src/data/pipeline.py) validates provider-format event arrays,
   deduplicates identical IDs and rejects conflicting duplicates. The extractor's
   input is the per-match provider JSON identified by `batch_manifest.json`, not
   the flattened event CSV. Relative paths resolve from the manifest directory;
   another computer needs the same cache layout or a correctly rebased manifest.
2. Each manifest `matches` entry contains `match_id`, `events`, `metadata` and
   `source_revision`. Metadata may be a flat object or provider match record;
   the batch reader also accepts a path to a metadata JSON object. Missing
   metadata is null, not inferred. Duplicate match entries are rejected.
3. [Batch extraction](../src/corners/batch.py) writes `corner_summary.csv`,
   optional `corner_summary.parquet`, and `run_manifest.json` with schema
   `corner_summary_batch_v1`. One row represents a corner starter, keyed by
   `(match_id, corner_event_id)`, including direct shots from corners.
4. The run manifest records settings, source-event hashes, normalized metadata
   hashes, source revisions, per-match counts/statuses and total corners.
   Matches with no corners remain in the manifest. Existing destinations are
   refused; a failed batch does not publish a partial run.

Ingestion also exports `events.csv`/optional `events.parquet` using
`src/data/validation.py::EVENT_FIELDS`; `source_event_json` preserves the full
event object in that flattened representation. Its `provider_xg` describes one
event, whereas summary `provider_xg_sum` aggregates attributed shots. Coverage
uses `data_coverage_v1` and `data_coverage_summary_v1`; unavailable/corrupt,
unmatched and downloads-disabled 360 cases must not be conflated.

## Actual corner summary columns (35)

The authoritative column order is `src/corners/batch.py::FIELDS`. These are
Python/Parquet types; CSV cells are text and must be parsed. Arrow fields permit
nulls; extraction and downstream validation determine which values are required.

| Columns | Type | Meaning |
| --- | --- | --- |
| `match_id`, `team_id` | integer | Provider match and attacking team IDs |
| `corner_event_id` | string | Starter event ID, not a generated routine ID |
| `team`, `taker` | string | Team and player display names; no exported taker ID |
| `period`, `minute`, `second`, `possession_id` | integer | Starter timing and provider possession label |
| `timestamp` | string | Provider timestamp within the period |
| `corner_kind` | string | `Pass` or `Shot` starter |
| `technique`, `foot`, `height` | string | Provider delivery attributes with `Unknown` fallbacks |
| `delivery_category` | string | `short`, `inswinging`, `outswinging`, `straight`, `unknown`, `direct_shot` |
| `start_x`, `start_y`, `end_x`, `end_y` | floating point | Starter location and pass/shot endpoint; missing remains null |
| `shot_count`, `goal_count` | integer | Attributed attacking shots and goals within the documented sequence |
| `led_to_shot` | boolean | Whether at least one shot was attributed |
| `provider_xg_sum` | floating point | Sum of provider xG; the extractor contributes zero for missing shot xG |
| `shot_event_ids`, `chain_event_ids` | list of strings | Ordered supporting event IDs; lists remain typed in Parquet |
| `stop_reason` | string | First applicable sequence-ending reason under extraction priority |
| `window_seconds`, `short_limit` | floating point | Outcome cap (null means uncapped) and native-coordinate short threshold |
| `competition_id`, `season_id` | integer | Competition-season IDs from manifest metadata |
| `competition_name`, `season`, `match_date`, `home_team`, `away_team` | string | Names, ISO date and fixture teams; missing metadata stays null |

CSV is UTF-8 with BOM; list cells contain JSON arrays, booleans are `True`/`False`,
and null cells are empty. Parquet uses int64, float64, boolean, string and
list-of-string fields. Parse JSON-list strings and nulls before comparing the
formats. CSV/Parquet byte identity is not expected.

Primary runs use a 15-second window and 15-unit short threshold; alternatives
are recorded as settings, not silently mixed. See [extraction methods](corner-extraction-methods.md)
for boundary priority and delivery classification. Exported `Unknown` alone does
not prove the raw technique field was absent. Unknown deliveries remain in
descriptive/outcome totals; prediction scoring eligibility is separately defined
by [analysis](evaluation.md), not by this exchange schema.

Missing competition/date metadata is allowed by the batch writer, but it cannot
support verified chronological/competition-stratified evaluation. Consumers must
apply their documented completeness/eligibility checks rather than invent dates.
The setup join is the exact `(match_id, corner_event_id)` pair; a corner row is
not evidence that its match has an available or usable 360 frame.

## Differences from the proposal and pending acceptance

The original design below is a proposed event/sequence table, not an implemented
canonical export. In particular, `corner_summary` uses `corner_event_id`, `team`,
`start_x/start_y`, `shot_count`, `goal_count` and supporting ID lists rather than
the proposed `event_id`, `team_name`, `origin_x/origin_y`, `is_shot/is_goal` and
`corner_sequence_id`. An ID list is not a substitute for exporting shot locations
or sequence duration. Recipient IDs, player IDs, routine success, duration,
shot-location tables and target-zone maps are not added to this summary by
documenting it. Some details remain available through provider JSON/source IDs.

No verified kloppy or course S0.1 adapter/schema comparison is evidenced here.
The external specification and team decision are needed before claiming
equivalence or accepting a deviation. This documentation records actual code;
it does not approve reduced scope or implement a new analytical method.

## Original proposed table: `corner_events` (historical reference)

The following column design is preserved as a proposal reference. It is not a
requirement that current downstream modules consume these unimplemented names.

| Column | Type | Description |
| --- | --- | --- |
| `match_id` | string | Unique StatsBomb match identifier. |
| `competition_id` | int | Competition identifier from StatsBomb metadata. |
| `competition_name` | string | Competition name, e.g. `FA Women's Super League`. |
| `season_id` | int | Season identifier. |
| `match_date` | string | Date in ISO format (`YYYY-MM-DD`). |
| `home_team` | string | Home team name. |
| `away_team` | string | Away team name. |
| `team_name` | string | Team that executed or received the corner event. |
| `team_id` | int | StatsBomb team identifier. |
| `minute` | int | Minute of the event, 0-90+ (or match-specific range). |
| `second` | int | Second within the minute. |
| `event_id` | string | Unique event identifier. |
| `event_type` | string | Event type such as `pass`, `cross`, `shot`, `goal`, `clearance`. |
| `set_piece_type` | string | Always `corner` for canonical corner records. |
| `starter_event_id` | string | Event ID for the event that initiated the corner sequence. |
| `corner_sequence_id` | string | Identifier that groups all events belonging to the same corner sequence. |
| `origin_x` | float | X coordinate of origin event in StatsBomb 360 frame. |
| `origin_y` | float | Y coordinate of origin event in StatsBomb 360 frame. |
| `end_x` | float | End X coordinate of the relevant pass/cross/shot. |
| `end_y` | float | End Y coordinate of the relevant pass/cross/shot. |
| `is_goal` | bool | Whether the sequence resulted in a goal. |
| `is_shot` | bool | Whether a shot occurred. |
| `is_successful` | bool | Whether the corner routine achieved its immediate objective. |
| `body_part` | string | Body part used for a shot or touch, e.g. `left_foot`, `right_foot`, `head`. |
| `player_name` | string | Subject player name. |
| `player_id` | int | StatsBomb player identifier. |
| `recipient_name` | string | Recipient player name, if applicable. |
| `recipient_id` | int | Recipient player ID, if applicable. |
| `notes` | string | Free-text annotation or edge-case note. |

## Coordinate conventions

- Event and 360 coordinates use provider-native pitch units; they are not metres.
- X values range from 0 to 120 and Y values from 0 to 80 unless explicitly stated otherwise.
- Parquet retains numeric types; CSV requires parsing text cells back to numbers.
- Use ISO-8601 strings for dates and booleans as `True`/`False` when writing CSV.

## Original exchange expectations (not a current artifact inventory)

The team should exchange the following artifacts:

1. `corner_events.csv` or `corner_events.parquet` from the extraction step.
2. `setup_summary.csv` from the setups module with routine categories and counts.
3. `analysis_summary.csv` from the analysis module with key metrics.
4. `team_dossier.md` or a notebook-based output from the dossier module.

## Original acceptance criteria (not a claim of current equivalence)

- Every module must read or write the same columns and types.
- No component should depend on a teammate's unfinished code to produce its first version.
- Sample fixtures in `tests/fixtures/` must validate the schema before full data ingestion is available.
