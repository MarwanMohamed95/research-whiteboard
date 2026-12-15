# Quickstart and Validation Guide: Article to Whiteboard Video (MVP)

**Plan**: [plan.md](plan.md) | **Data model**: [data-model.md](data-model.md) |
**Contracts**: [contracts/](contracts/)

This is a run-and-validate guide for each phase checkpoint. Commands refer to the layout in
[plan.md](plan.md#project-structure); they become runnable as the phases land.

## Prerequisites

| Need | Version | Notes |
|---|---|---|
| Linux | Ubuntu 24.04 LTS (reference) | Other distributions are expected to work but are not benchmarked |
| NVIDIA GPU + driver | ≥ 8 GB video memory, driver supported by the pinned Ollama | NFR-011 |
| RAM / disk | 16 GB / ≥ 30 GB free in the data directory | |
| Ollama | version pinned in `models.lock`, listening on `127.0.0.1:11434` only | Installed by the user (MIT) |
| FFmpeg | ≥ 6, built with `libx264` and the native `aac` encoder | `ffmpeg -encoders | grep -E "libx264|aac"` |
| Python + uv | 3.12, uv ≥ 0.5 | |
| Node.js | 22 LTS | Build-time only |

## First run

```bash
uv sync --project backend                 # backend + dev dependencies
uv sync --project tts-sidecar             # isolated Piper (GPL) environment
npm --prefix frontend ci && npm --prefix frontend run build   # static export, telemetry off
uv run --directory backend rwb            # starts API + worker, opens http://127.0.0.1:<port>
```

Expected: the **System** screen shows RAM, disk, GPU, Ollama and FFmpeg status. The **Model setup**
screen lists `qwen3:8b-q4_K_M` (≈ 5.2 GB, Apache-2.0) and `en_US-ljspeech-high` (public-domain
dataset), with sources and sizes. **Nothing downloads until you agree** (NFR-001a).

## Test commands

```bash
uv run --directory backend pytest                     # default group = -m "not eval and not gpu": fast unit, integration, contract tests and the SC-013 golden set; no GPU, no network
uv run --directory backend pytest -m eval             # slow tests that need no GPU (SC-006, SC-022 no-figures video); run at every checkpoint, on any machine
uv run --directory backend pytest -m gpu              # evaluation/benchmarks needing the GPU, Ollama or an installed model; benchmark machine
scripts/check.sh                                      # local CI: lint, types, layering, default pytest group, licenses, frontend tests and build
scripts/check.sh --eval                               # the same plus the eval group; every phase checkpoint runs this
uv run --directory backend python tests/fixtures/corpus/download.py   # optional: fetch non-open eval articles into the git-ignored corpus/external/
uv run --directory backend lint-imports               # Principle IV layering contract
npm --prefix frontend test                            # Vitest
npm --prefix frontend run e2e                         # Playwright, backend with fake model adapters
```

## Checkpoint validations

Each phase merges to `main` only when its checkpoint passes (see [plan.md](plan.md#delivery-phases)).
Every checkpoint runs `scripts/check.sh --eval` (the default group plus `eval`, on any machine), plus
the `gpu` tests listed for that phase, on the benchmark machine.

### Setup

- `pytest` passes, `lint-imports` passes, the frontend builds, and
  `THIRD_PARTY_LICENSES.md` lists every dependency added so far.

### Foundational

1. Start, kill the worker process during a fake heavy job, restart: the job shows as
   **interrupted**, nothing restarts on its own, and **Resume** continues from the next unit
   (FR-061).
2. Enqueue three fake heavy jobs in two projects: only one runs; the others show queue positions;
   editing an input of a queued job removes it with a message (FR-005a).
3. Model setup with a local fake registry: decline → nothing downloaded; accept → a corrupted file is
   rejected by checksum; interrupt → resume continues without re-downloading completed files.
4. Machine below minimum (simulated probe): GPU steps are listed as unavailable; light-lane steps and
   opening and editing projects still work (NFR-011). Upload arrives in Phase 2 and is re-checked at
   the User Story 1 checkpoint (decision A6).
5. Logs contain stage, IDs, duration and outcome, and no absolute paths (NFR-006).

### User Story 1 (script)

Upload the benchmark PDF (an openly licensed paper under `backend/tests/fixtures/corpus/open/`,
listed in `corpus/MANIFEST.toml`):

- Metadata and found/missing standard sections appear (scenario 1).
- The analysis shows every item with a page reference; opening a reference shows the quote (2, 3).
- Regenerate one section: other sections and manual edits are unchanged (4).
- Set target 30 s with a long script: approval is blocked with "over by N s" (5).
- A seeded unsupported sentence is flagged with a reason and blocks approval until it is fixed or
  accepted (8; FR-025a).
- A statement sourced from a block containing a formula is rated unclear automatically and has no
  accept option (`409 formula_statement_not_acceptable` if accepted through the API); re-sourcing
  it, setting it to connective or removing it clears the flag (decision A11).
- A number not found in its passage (`number_unmatched`) and a citation that is not in the
  article's reference list (`unsupported_citation`) have no accept option either
  (`409 number_unmatched_not_acceptable`, `409 unsupported_citation_not_acceptable`). Correcting the
  number, re-sourcing or removing the statement clears the number flag; removing the citation or
  the statement clears the citation flag (decisions A10, N1).
- Edit the script while a dependent job runs: the edit returns `409 running_job_conflict` naming
  the job; confirming cancels the job and applies the edit (decision A4).
- `uv run --directory backend pytest -m eval -k sc006` (no GPU; also run by `scripts/check.sh --eval`): SC-006 on the committed openly licensed PDFs.
- `uv run --directory backend pytest -m gpu -k sc018_script`: upload to script ready ≤ 10 min under benchmark conditions.

### User Story 2 (storyboard)

- Generate from the approved script: partition check passes (every sentence exactly once, in order).
- Reorder, delete, add, edit a chart value without a reference → approval blocked (scenario 4).
- A diagram value or narration item whose number is not in its passage, and narration with an
  unsupported citation, block approval with no accept option; correcting, re-sourcing
  (`relink_narration`, or the element's fact reference) or removing clears them (decision N1).
- Regenerate one scene's visuals: the other scenes are byte-identical in the stored version (6).
- Scene still renders and contains no original figure image (FR-021a).
- Edit the approved script after the storyboard exists, re-approve it, choose **Keep and adjust**:
  the storyboard is relinked, mismatched scenes are flagged and approval stays blocked until they
  are fixed (decision A3).
- `uv run --directory backend pytest -m gpu -k sc019`: storyboard ≤ 5 min.

### User Story 3 (video)

From an approved 6-scene storyboard:

- **Generate audio** first: each scene's audio can be played; **Render preview** is refused with
  `audio_required` until audio exists, and is started separately afterwards (decision A2; FR-051).
- Preview: 960×540, 30 fps, narration, burned-in subtitles, hand drawing.
- Final: `ffprobe` reports 1920×1080, 30 fps, h264, aac, duration ≤ 300 s, ends with the attribution
  card (SC-011).
- Subtitle cue starts within 0.25 s of the hand-annotated word onsets in the 3-scene golden set;
  text matches narration (SC-013; decision A9). `uv run --directory backend pytest -m gpu -k sc013_drift` confirms the golden
  set still matches the installed voice.
- Drawing ends ≤ 1 s after narration in every scene (SC-014).
- `uv run --directory backend pytest -m gpu -k "sc020 or sc021"`: preview ≤ 5 min, final ≤ 20 min.
- SC-001 acceptance run: 30–60 s video, ≥ 2 technical diagrams, ≥ 1 illustration.

### User Story 4 (single-scene rebuild and resume)

- Change scene 3 narration, re-approve, run **Generate audio** (only scene 3 is synthesized), then
  re-export: logs show cache hits for scenes 1–2 and 4–6 segments and audio; Generate audio plus
  re-export take ≤ 35 % of the full export, audio included (SC-015; decision A2).
- Kill the app mid-render; restart: render offered first, resumes from the next scene (SC-016).

### User Story 5 (URLs)

With the local test web server (fixtures for robots variants, redirects, paywall, listing page) and
a live set of ≥ 10 public sites (run manually, never in CI):

- A submitted URL becomes an **intake**, not a project; it is not in the project list while its
  checks run (decision A1).
- PDF link and HTML article produce the same metadata view; HTML references show URL + heading +
  quote (scenarios 1–3).
- A page declaring a full-text PDF pauses the intake and offers page or PDF (scenario 4).
- Every rejected URL leaves no project and no intake, and shows its specific error (scenarios 5–9).
- Robots disallowed / unreadable → nothing fetched; absent → only the page and its images, one at a
  time (SC-009).
- Private address, redirect to private address, credentials in URL, >5 redirects → rejected (SC-010).
- Listing page → "no article found" (SC-007); paywall/sign-in → "not publicly accessible" (SC-008).
- The extraction package contains no domain names (NFR-008 test).

### Polish

- Full SC sweep on the evaluation sets (openly licensed articles committed; others downloaded into
  `corpus/external/`); benchmark report records hardware, driver, Ollama version and the
  `models.lock` hash.
- Real hand asset in place; `THIRD_PARTY_LICENSES.md` complete; diagnostics export redacted.
