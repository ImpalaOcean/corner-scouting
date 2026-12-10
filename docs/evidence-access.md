# Shared evidence access

Checked December 10, 2026 by Mohammed Hassan. All three files were downloaded from the team Drive through the connected reviewer account. Downloaded byte counts and SHA-256 values matched Drive metadata; ZIP CRC checks passed. This establishes access for that account, not public access or permission for every team member.

| Evidence | Download | Bytes | Inventoried file hashes verified |
| --- | --- | ---: | ---: |
| Primary extraction, analysis and original dossier | [corner-scouting-evidence-v2.zip](https://drive.google.com/file/d/1z5MsP1DWF57OKzJ03DzBOcMged86_ZDb/view) | 17,207,965 | 106 |
| Systems comparisons, reproduction and timings | [systems-evidence-2026-11-20.zip](https://drive.google.com/file/d/1B_kP1JBe8uObxfx9hFDxKJm5xIYJpKhl/view) | 44,880,751 | 260 |
| Six team views across three cutoff-safe fixtures | [corner-scouting-six-team-dossier-handoff-2026-12-07.zip](https://drive.google.com/file/d/1vL5zIWj-d602XwHZG4qaDpSa7KYeKIQf/view) | 540,074 | 63 |

SHA-256 of each downloaded ZIP:

```text
corner-scouting-evidence-v2.zip
721d0081f9fb518e78d9aed0616c671ec395d9f4fa2751c8db0a30eda9829b9f

systems-evidence-2026-11-20.zip
55b0990f0fe0866edb9123ef2e35074325814b69797667af48b85c6908d0d4a8

corner-scouting-six-team-dossier-handoff-2026-12-07.zip
433d79345ebcf387320464b937fd43851aa33b330dd47d8996ffff8fb823a7de
```

To verify a download in PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 'PATH_TO_DOWNLOADED_ZIP'
```

The primary inventory is `bundle/manifest.json` (106 entries); its paths are relative to `bundle/`. The systems inventory is `CONTENTS.json` (260 entries). The six-team inventory is `manifest.json` (63 entries). Inventory files and other packaging metadata explain why total file counts are 107, 262 and 65 respectively. Every inventoried file's SHA-256 was checked; the primary and six-team entry sizes were also checked.

These archives preserve historical execution evidence. Their README status notes, absolute paths, code revisions and selection receipts describe those executions. They do not supersede the [current execution guide](reproducibility.md). The initial systems upload failure is resolved; the historical failure receipt remains preserved.

The bundles are not raw provider caches. Full workflow reproduction needs the pinned provider data and manifests described in [the experiment protocol](systems-experiments.md); the checked-in fixture needs no download. Inspecting archived results does not require rerunning a benchmark. Archived dossiers and selection plans require their exact matching input bytes and code identities. For current code, generate fresh plans as documented rather than editing receipts or applying an already integrated historical patch.

The six-team handoff includes blank reader records. Their availability is not completed independent evaluation, reader agreement or proof of usefulness. Human responses and final submission approval remain separate team tasks.
