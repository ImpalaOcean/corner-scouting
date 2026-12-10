# src/data/

This folder loads and validates StatsBomb data, records a pinned cache and coverage,
and writes the provider-JSON manifest used by corner extraction. It also writes
flattened event CSV/optional Parquet. These exports are not a verified kloppy/lab
canonical-schema conversion; see [the data contract](../../docs/data-contract.md).

Ingestion owner and original ingestion implementation: Ebtesam Aloubid
(`7d85da9`). Diego provides extraction/handoff integration; Utkarsh owns the
downstream setup/spatial module. The repository's original scaffold is retained.

Responsibilities:
- Download or cache competition, match, and event data from StatsBomb.
- Validate file integrity and schema on ingestion.
- Produce provider event files and a `batch_manifest.json` with paths, IDs,
  metadata and source revisions for the batch extractor.

Current entry point: `python -m src.data --config <config.json> --offline --parquet`.
Use a new output directory and an existing verified cache for offline operation.
This command is documented here, not executed as part of schema clarification.
