# Approved paper source

Diego reports that the team accepts the documented scope deviations and approves the ten-page candidate from source `27698a9deec28a4b7666ceb8abc163acf8880f53`. The approved PDF is `corner-scouting-submission-candidate.pdf`, SHA-256 `0469d862cbf9c9711e6904c1bd0d103371fd8bb47a304cba4097fb4816d48d07`. Course-form submission by Diego and its receipt remain pending. For the exact paper, check out the approved commit. The build commands below also apply to that revision.

## Historical build guidance

# Current candidate source and build

Use the current paper branch or the December 17 final-review source ZIP. The review manifest pins the source commit and candidate PDF. Earlier December 14 and December 13 builds are historical. See [build status](BUILD-STATUS.md).

The current paper is **[draft PR #29](https://github.com/ImpalaOcean/corner-scouting/pull/29)**,
not a paper directory on main. The public source below is sufficient to build
without Diego's computer, an old source ZIP, Drive or a private compiler path.
All tables, figure assets and references are tracked in `paper/`.

The author-finalized manuscript snapshot is `82979a48a21675e1e0bf41ed0a23df3d861a6208`. Its recorded candidate
has **10 pages**, filename `corner-scouting-authors-confirmed-candidate-2026-12-13.pdf`,
SHA-256 `0843fcc13b7f9a938399c83c48960bc9f721967824a25b89e4d5026db1e1251b`.
Names, order and shared affiliation are confirmed as supplied by Diego. The PDF
is currently a separately preserved course-submission candidate, not a download
contained in this Git tree. Do not substitute an older hosted v4 PDF for it.
Source/code are public; final approval and submission remain pending.

## Build from public source

Obtain the paper branch (or use the corresponding GitHub source ZIP):

```powershell
git clone --branch codex/paper-evidence-draft https://github.com/ImpalaOcean/corner-scouting.git
cd corner-scouting
git rev-parse HEAD
cd paper
New-Item -ItemType Directory -Path ../outputs/paper-candidate -ErrorAction Stop
tectonic -X compile main.tex --outdir ../outputs/paper-candidate --keep-logs --keep-intermediates
```

Install [Tectonic](https://tectonic-typesetting.github.io/en-US/install.html)
using an official binary/package for your operating system, or use a complete
TeX distribution with XeLaTeX, `latexmk`, BibTeX, `acmart` and
`ACM-Reference-Format`. Its alternative command, after making the new output
directory, is:

```powershell
latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=../outputs/paper-candidate main.tex
```

The source uses `acmart` with `sigconf,nonacm`, plus `placeins`, `seqsplit` and
`balance`; bibliography processing is BibTeX, not Biber. No Python data packages
or raw data are needed to compile existing figures. The recorded build used
Tectonic0.17.0/XeTeX/acmart1.83; another TeX distribution may repaginate. Preserve
formatting, check citations/overflow and inspect every page of the new build;
do not assume bitwise correspondence to the recorded PDF. Record the actual
checkout SHA and tool versions. See [BUILD-STATUS.md](BUILD-STATUS.md).

## Overleaf alternative

Download the paper branch's source from GitHub, and upload the **contents of
`paper/`** into a new Overleaf project: `main.tex`, `references.bib`, `figures.tex`,
`tables.tex`, `figures/` and `tables/`. Set `main.tex` as the main document,
select XeLaTeX, and recompile. Keep `sigconf,nonacm` and use the supplied sources
rather than an unrelated template. Check all six bibliography keys and each
figure/table input. No November v4 archive is needed for the current build.

Reader feedback is complete as joint AI-assisted internal feedback, not
independent agreement or proof of general usefulness. Remaining scope decisions
and final submission authorization are separate from source/build availability.

## Historical archives and instructions

The material below describes older v4/nine-page checkpoints and retains their
original hashes/paths. It is not the current build recipe, author status or PDF.

# Historical v4 build guide and current draft handoff

The November 28 v4/eight-page instructions and archived ZIP below reproduce a
historical baseline, not the current nine-page draft or a final submission build.
Read [BUILD-STATUS.md](BUILD-STATUS.md) first. For the historical December 9 sources, the recorded pointer was #29's
`3d8e43380dd4c8aa2035a86a2601b7e39a2fc966` snapshot and all its assets, not the old
ZIP. The build/inspection procedure remains applicable, with a new destination
and newly recorded hashes. Do not claim correspondence to an older PDF.

The dated "additional dossiers pending" statements below describe earlier work:
generation is now complete for six eligible team views in three fixtures. Reader
evaluation and acceptance of that packaging remain pending. No rebuild or final
submission approval accompanies this documentation correction.

Prepared November 27, 2026 on draft PR #29's existing `codex/paper-evidence-draft` worktree, HEAD `d561789f34584d5008457b3efd86dbb738b957ed`, with preserved uncommitted work. The supplied v3 PDF has ten pages. V4 removes intermediate section float barriers and the forced reference-page break, reflows tables at the normal class text size and adds checked related work. Methods, numerical results and image pixels are preserved. The local build and its exact PDF hash are recorded separately in `paper-v4-preparation-2026-11-27/v4-verification.json` in the ChatGPT workspace. The local v4 PDF has eight pages; references begin on page8, which also contains main text. This is a draft, not submission approval.

## Upload and build

1. Use the new `corner-scouting-overleaf-source-v4-reconciled-2026-11-28.zip` from local `paper-source-reconciliation-2026-11-28/` in a new Overleaf project, preserving older projects and archives. It contains a fresh accurate source manifest and flat root sources. Do not substitute its new checksum for an older archive receipt.
2. Set the main document to `main.tex`. Keep `\documentclass[sigconf,nonacm]{acmart}` and the source fonts/geometry unchanged.
3. Select **XeLaTeX** to match the local engine family, and record the chosen TeX Live version. The local check used Tectonic 0.17.0 (XeTeX), LaTeX2e 2021-11-15 patch level 1 and acmart 1.83 (2022-02-19), with its ACM reference style. Overleaf's newer packages, or pdfLaTeX, may change line breaks and page count. A newer build must be inspected separately; exact output-byte equality is not promised across engines/package versions.
4. Recompile from scratch. Bibliography uses BibTeX via `ACM-Reference-Format`, not Biber. All six keys must resolve: `statsbomb`, `program2026`, `davis2024`, `pappalardo2019`, `wang2024`, `gneiting2007`. StatsBomb has no asserted publication year; explicit `n.d.` avoids the older style's nested-bracket/no-date parsing failure without inventing a date. The note records the actual access date and pinned revision.
5. Inspect the log for missing files, errors, unresolved citations/references and overfull boxes. Tables use natural `\normalsize` text, with no global scaling. The corpus and two primary tables are single-column; the wide sensitivity tables use full-width natural-size panels. Primary targets are grouped rather than repeated in a narrow extra column.
6. Review every rendered page: confirm normal two-column reading order, no orphaned nearly empty left column, continuous systems/dossier text beneath spatial floats, and references after the conclusion in reading order. A single final float barrier preserves reference ordering without forcing a new page. Confirm all figure cells, sample counts and the common 0--6 scale are visible and readable.
7. Download the PDF and full build log into a **new** local output folder; record PDF/source ZIP hashes, engine and package versions. Count pages from that PDF, not from source length. Clarify with the instructor whether references count toward the seven-page requirement; page count alone is not completion. Do not pad spacing or add unverified text.

## Local reproduction

With the portable compiler path adjusted to the actual workspace, run from `paper/`:

```powershell
& "ABSOLUTE_PATH_TO/tectonic.exe" -X compile main.tex `
    --outdir "ABSOLUTE_NEW_BUILD_DIRECTORY" --keep-logs --keep-intermediates
```

Create the output directory first. A normal full TeX distribution can instead run `latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=ABSOLUTE_NEW_BUILD_DIRECTORY main.tex`. The compiler may fetch TeX packages; this is manuscript compilation, not an experiment or provider-data download. Generated files remain outside Git.

## Still pending

Authors, author order and affiliations require confirmation. Additional dossiers covering at least three further distinct teams, independent reader evaluation, scope decisions and owner sign-off remain pending. Related work is now drafted from checked primary publications, but needs subject-owner review. The evidence index distinguishes verified saved bytes from supplied executions. No claim of usefulness, new experiment, accepted proposal deviation or complete submission follows from this build. See [UNRESOLVED.md](UNRESOLVED.md) and [figure-sources.md](figure-sources.md).


## Verified November 28 state

Reconciled November 28, 2026: the supplied balance package/command, ragged-bottom layout, pending-city placeholder, source-hash wrapping and verified article lengths (Pappalardo15 pages; TacticAI13) are now integrated locally. Publisher PDF footers verify the page counts; article numbers236/1906 are retained. The build succeeds at eight pages with no overfull boxes or unresolved citations/references. All pages were visually checked. Pages1?5 and8 differ from the previous PDF; pages6?7 are pixel-identical. No pixel-identical or bitwise correspondence with the older PDF is claimed. All seven table files and the figure PNG remain byte-identical. Authors, additional dossiers, reader evaluation, scope decisions and section review remain pending.

- [paper-preservation](https://drive.google.com/file/d/1PYaAn79yNf4-J40n5VT7QMpPvbeZJBgh/view): 2566585 bytes; SHA-256 `fc89b40867d19d8204f33df6f476d7da084ef895a53b58046dfacc77fab6ae8a`, hosted bytes verified November 28, 2026.
- [systems](https://drive.google.com/file/d/1B_kP1JBe8uObxfx9hFDxKJm5xIYJpKhl/view): 44880751 bytes; SHA-256 `55b0990f0fe0866edb9123ef2e35074325814b69797667af48b85c6908d0d4a8`, hosted bytes verified November 28, 2026.

The supplied nested fixed ZIP remains unchanged at the project parent folder with checksum0b129a144635bd84353b7fc59745a6db636e91ad7cd6e40efe08b9cf059a4e31. The fresh archive uses flat paths and corrected hashes for the integrated sources. Historical build receipts retain their original paths and checksums. No experiment was rerun or old archive modified.
