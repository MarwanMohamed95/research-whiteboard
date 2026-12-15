# Implementation Plan: Article to Whiteboard Video (MVP)

**Branch**: `main` (planning); delivery uses one branch per phase, see [Delivery phases](#delivery-phases)
| **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-paper-to-whiteboard-video/spec.md`; constitution
v1.1.0. Both are the source of truth and are not changed by this plan.

## Summary

A local, single-user web application that turns a PDF or a public article URL into a narrated
whiteboard video of up to 5 minutes. The workflow is extract → analyze → script (user-approved) →
storyboard (user-approved) → media → preview → export.

Technical approach:

- **Backend**: Python 3.12 + FastAPI, built as a ports-and-adapters architecture. The domain and
  application layers never import FastAPI, the UI, Ollama, Piper, Skia or FFmpeg.
- **Storage and jobs**: SQLite plus a content-addressed blob store. Every derived output is cached
  by a hash of its inputs, which makes per-scene rebuilds and resumable jobs part of the data model
  from the start.
- **Execution**: a persistent single-slot job queue runs heavy steps one at a time in a separate
  worker process.
- **Language model**: `qwen3:8b-q4_K_M` through a local Ollama.
- **Traceability**: verbatim quotes are created once and checked deterministically; later steps can
  only cite fact IDs; numbers are checked against quotes and meaning is checked by the model.
- **Speech**: Piper v1.9.1 with the `en_US-ljspeech-high` voice, run as a separate GPL sidecar
  process. Its phoneme alignments give subtitle timing.
- **Rendering**: a small custom Skia renderer draws sanitized vector strokes progressively, with
  the hand following the pen tip, and pipes frames to FFmpeg for H.264/AAC MP4.
- **UI**: Next.js as a static export served by the backend on `127.0.0.1`.

## Technical Context

**Language/Version**: Python 3.12 (backend, worker, renderer); TypeScript 5 / Node.js 22 LTS
(frontend build only).

**Primary Dependencies**:

- **Web**: FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2 + Alembic.
- **Fetching and extraction**: httpx, Protego, trafilatura ≥ 1.8, pdfplumber/pdfminer.six, pypdf,
  pypdfium2, lingua, pysbd.
- **Rendering**: skia-python, svgelements, defusedxml, Pillow.
- **System checks**: nvidia-ml-py, psutil.
- **External services and tools**:
  - Ollama (`qwen3:8b-q4_K_M`);
  - Piper v1.9.1 sidecar (`piper-tts[alignment]`, voice `en_US-ljspeech-high`);
  - system FFmpeg with libx264.
- **Frontend**: Next.js (static export) + React.

All choices and licenses: [research.md](research.md), [THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md).

**Storage**: SQLite (WAL) at `$XDG_DATA_HOME/research-whiteboard/app.db`; content-addressed blobs
under `blobs/`; voice files under `models/`; logs under `logs/`.

**Testing**:

- **Backend**: pytest (+ Hypothesis), offline adapter tests with an injectable DNS resolver and a
  local HTTP server, contract tests for API and ports, import-linter for layering. Tests fall into
  three groups, with markers registered strictly (`--strict-markers`):
  - **default** (no marker): fast tests run after every change, `pytest -m "not eval and not gpu"`
    (the configured default); this includes the SC-013 golden-set check (decision A9);
  - **`eval`**: slow tests that need no GPU: the SC-006 extraction evaluation and the SC-022
    no-figures video test, which renders a full 1920×1080 video; run at every phase checkpoint, on
    any machine (decision A13 and its follow-ups). Other tests that render video stay in the
    default group until they are timed; moving one needs the owner's approval;
  - **`gpu`**: evaluations and benchmarks that need the benchmark machine: its GPU, Ollama or an
    installed model (the language model or the voice; the SC-013 drift check needs only the
    voice); run at the checkpoints the delivery table names, on the benchmark machine.

  `scripts/check.sh` runs the default group; `scripts/check.sh --eval` adds the `eval` group.
- **Frontend**: Vitest + Testing Library; Playwright end-to-end tests against fake model adapters.
- **Build and test support** (owner decision at Phase 0, 2026-12-15): `uv_build` (uv's build
  backend) for both uv projects; TypeScript 5; jsdom as the Vitest DOM; `@types/react`,
  `@types/react-dom` and `@types/node`, which the Next.js TypeScript build requires. All dev-only
  and recorded in `THIRD_PARTY_LICENSES.md`.

**Target Platform**: Linux desktop (Ubuntu 24.04 LTS reference) with an NVIDIA GPU of about 8 GB.
The UI runs in a local browser at `http://127.0.0.1:<port>`.

**Project Type**: local web application (backend + static frontend) plus a separate speech sidecar.

**Performance Goals** (spec benchmark conditions):

| Criterion | Measure | Target |
|---|---|---|
| SC-018 | PDF to script ready for review | ≤ 10 min |
| SC-018 | HTML URL to metadata view | ≤ 1 min |
| SC-019 | Storyboard generation | ≤ 5 min |
| SC-020 | 60 s preview | ≤ 5 min |
| SC-021 | Final 60 s export | ≤ 20 min |
| SC-015 | Single-scene re-export | ≤ 35 % of a full export |
| NFR-005 | UI interactions | ≤ 1 s |
| NFR-005 | Progress updates | at least every 5 s |

**Constraints**:

- Offline after the one-time model setup.
- At most one heavy step running at a time.
- About 7 GB of video memory used by the language model, so speech and rendering run on the CPU.
- No original figures, images or full text in any export.
- Videos are no longer than 5 minutes and in English only.

**Scale/Scope**: one user per installation, a few dozen projects, articles up to 100 pages or 60,000
words, videos up to 300 s, about 15 screens.

### Benchmark configuration (fixed; resolves the spec's "Model configuration")

| Item | Fixed value |
|---|---|
| Hardware | Reference instance of NFR-011: NVIDIA RTX 4060 8 GB (or another 8 GB NVIDIA card), 8-core desktop CPU, 16 GB RAM, NVMe SSD, Ubuntu 24.04. The report records the actual machine |
| Language model | `qwen3:8b-q4_K_M`: Qwen3-8B, 8.19 B params, Q4_K_M, ≈ 5.2 GB; digest pinned in `models.lock`; `num_ctx` 8192; f16 KV cache; thinking off; temperature 0.3 (writing) / 0.0 (meaning check); seed 1234; keep-alive 10 min |
| Voice | Piper v1.9.1, `en_US-ljspeech-high` (22,050 Hz mono), CPU, alignments enabled; sha256 pinned |
| Rendering | Custom Skia renderer, CPU; preview 960×540 / final 1920×1080 at 30 fps; libx264 `veryfast` CRF 26 / `medium` CRF 20; AAC-LC 48 kHz 128 / 160 kb/s |
| Articles | The spec's benchmark PDF and HTML article, stored as fixtures |
| Video | 60 s target; 6 scenes = 2 technical diagrams, 1 chart, 3 illustrations |

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design (below).*

| Principle / rule | How the plan complies | Result |
|---|---|---|
| **I. Scope**: PDF + public HTML only | Inputs limited to upload/URL, PDF/HTML decided from bytes; nothing outside the spec is planned | Pass |
| I. English only, no RTL | English-only prompts, language gate on input, LTR UI | Pass |
| I. ≤ 5 min enforced in business logic | Duration rules in `domain/` (script, storyboard, timing plan, render), not only the UI | Pass |
| I. Script and storyboard approval before generation; an edit resets approval | Domain gate functions called by every use case; approvals bound to content hash | Pass |
| **II. Local, zero-cost** | Ollama, Piper and FFmpeg all local; no paid services; network only for user URLs and the one-time setup | Pass |
| II. Cloud integrations off by default | None exist; Next.js telemetry disabled | Pass |
| II. Licenses compatible and documented before adoption | `THIRD_PARTY_LICENSES.md` created during planning; copyleft kept out of process; restricted voices and models rejected | Pass (project license itself still open, see Open decisions) |
| **III. No invented results** | Quotes only from fact extraction, verified by exact match; later steps cite fact IDs; numbers checked; meaning checked | Pass |
| III. Per-format references (PDF page + passage; HTML URL + heading + excerpt) | `SourceLocation` union + verbatim quote + offsets | Pass |
| III. HTML content and retrieval time retained | `Source` keeps the original blob, final URL, `retrieved_at`; no silent re-fetch | Pass |
| III. All model output typed and validated | JSON-schema-constrained output plus application-layer validation and retry | Pass |
| **IV. Modular, typed boundaries** | Ports and adapters; Pydantic models at every boundary; import-linter contract | Pass |
| IV. Business logic independent of UI and renderer | `domain/` + `application/` import neither; renderer behind `RenderEnginePort` | Pass |
| IV. Resumable long steps | Persistent jobs with units; resume skips completed units | Pass |
| IV. Cache keyed on inputs; rebuild only changed scenes | Content-addressed cache with per-scene key chain from the first phase | Pass |
| **V. Tests for PDF and HTML extraction, script generation, storyboard validation, audio timing, rendering** | Each phase includes them (see Delivery phases); GPU evaluation at checkpoints | Pass |
| V. Error handling and useful logs | Error-code catalogue; JSON logs with stage, IDs, duration, outcome | Pass |
| V. Small tasks; nothing outside spec | Phase-per-story delivery; scope taken from spec only | Pass |
| **VI. Upload and URL validation, SSRF, redirects, limits** | Single fetcher with pinned IP, per-hop checks, caps | Pass |
| VI. Safe HTML; never execute scripts | Extraction from the HTML string only; the UI never renders source HTML | Pass |
| VI. No bypassing; robots.txt with conservative fallback | Protego + the outcome table in research R10 | Pass |
| VI. Copyright: no original figures, images or full text in exports; attribution | Figures stored for reference only; attribution card + script export; SC-022 test | Pass |
| VI. Sanitize SVG | Allowlist sanitizer; programmatic SVG; PNG-only previews in the UI | Pass |
| VI. No secrets or paths exposed | Path-free error catalogue; log redaction; blob endpoints | Pass |
| **Workflow**: no implementation before spec, plan and tasks are reviewed; no silent dependency changes | This plan proposes all dependencies; changing any (e.g. Qwen3.5) requires a plan amendment | Pass |

**Post-design re-check (after Phase 1)**: Pass. The design artifacts ([data-model.md](data-model.md),
[contracts/](contracts/), [quickstart.md](quickstart.md)) introduce no new violations. Two items
need owner attention but are not violations: the project's own license (open decision) and the hand
asset (to be created).

## Preferred stack versus constitution and spec

| Preference | Decision | Conflict? |
|---|---|---|
| Next.js frontend | **Kept**, as a static export served by the backend; telemetry disabled; no remote fonts | No. Adjusted so no Node server runs and nothing phones home |
| FastAPI backend | **Kept**; confined to `api/`; bound to 127.0.0.1 with Host/Origin/token checks | No |
| SQLite + local files | **Kept**; files content-addressed (needed for caching, R9) | No |
| Qwen through Ollama | **Kept**: `qwen3:8b-q4_K_M` | No. Qwen3.5-9B (newer, also Apache-2.0) rejected for now because 6.6 GB leaves no headroom on 8 GB; switching needs a plan amendment backed by a benchmark |
| Ollama model download | **Kept, with additions**: product-side consent screen and manifest-digest pin verified after pull | Partial. Ollama alone does not ask for consent or fix the tag's content, so the product adds both (R3) |
| Piper, one English voice | **Kept**: v1.9.1 + `en_US-ljspeech-high` | **Yes, resolved**: Piper is GPL-3.0, so it runs as a separate sidecar process instead of in-process. The common `lessac` voice is research-only and is excluded |
| Rendering engine (open) | **Custom Skia renderer + system FFmpeg** | Remotion rejected (license requires payment above 3 people). FFmpeg+libx264 is GPL, so it is run as an external executable, not bundled |

## Interpretations recorded (spec wording → design)

1. **"Rendering" in FR-005a** means video rendering (preview/final segments). A scene **still** is a
   single frame and runs in the light lane, so stills do not wait behind language-model jobs.
2. **"Fade" transition (FR-048)** is a fade through white, contained within each scene, so scenes
   remain independently rebuildable (FR-058).
3. **Editing an input of a *running* heavy job** cancels it after the user confirms (FR-005a covers
   queued jobs; running output would violate FR-003). Mechanism: `409 running_job_conflict`, then
   the same request with `confirm=true` (decision A4).
4. **robots.txt served as HTML or unparseable with status 200** is "unreadable" → nothing fetched
   (constitution VI: "content that cannot be parsed").
5. **The 5-minute limit includes the attribution card and pauses**. The narration budget is target
   minus that overhead (FR-057, SC-012).
6. **Rounded numbers are not forgiven** by the number check (FR-025). By decision N1 the flag
   cannot be accepted: the user corrects the number, re-sources the statement to a passage that
   contains it, or removes the statement. The same holds for unsupported citations (FR-026): the
   user removes the citation or the statement.
7. **Supported GPUs**: NVIDIA (benchmarked). AMD cards that Ollama supports pass the load probe but
   are not benchmarked in the MVP.
8. **Formulas (spec edge case, decision A11)**: "formulas that cannot be read reliably are not
   narrated as facts" is applied literally. Every block marked `has_formula` is treated as
   unreliable. A statement sourced from such a block is rated unclear, blocks approval, and **cannot
   be explicitly accepted** (`409 formula_statement_not_acceptable`). It clears once no referenced
   block has `has_formula`: the user re-sources it, sets it to connective, or removes it. Acceptance
   (FR-025a) stays available for meaning flags not caused by a formula, and for unsourced
   user-written claims (FR-031); number and citation flags cannot be accepted (decision N1).

## Decisions on task open issues (2026-12-15)

The owner decided the open issues raised by [tasks.md](tasks.md#resolved-issues). None of them
changes the spec or the constitution.

| # | Decision | Documents updated |
|---|---|---|
| A1 | **URL intake**: a submitted URL becomes an intake, which is not a project and is not listed. Every check runs as an `intake_url` job, and the project is created only when all of them pass. A rejection deletes the intake and shows the specific error. The full-text-PDF choice (FR-016) happens at intake | data-model (Intake), http-api (`/api/intakes`), research R8/R10 |
| A2 | **Generate audio** is its own heavy step. The user listens to each scene, then starts **Render preview** separately; otherwise the render returns `409 audio_required`. SC-020 is measured with the two steps run back to back | data-model (stages, Render), http-api, research R8, quickstart |
| A3 | **Relink** an existing storyboard to the newly approved script version (`relink_script`). The partition is re-checked, and mismatched scenes are flagged (`narration_mismatch`, `unassigned_sentence`) and block approval. Regenerating the storyboard remains the alternative | data-model (Storyboard), http-api |
| A4 | An edit that would cancel a **running** dependent job returns `409 running_job_conflict` naming the job. Repeating the request with `confirm=true` cancels the job and applies the edit (script and storyboard `PATCH`) | http-api, data-model (Job), research R8, Interpretation 3 |
| A5–A7, A15 | Accepted as written in tasks.md: the alignment patch and words-per-minute calibration happen in Phase 4 (estimates use 150 wpm before then); the Foundational upload check moves to Phase 2; the PDF half of SC-003/004/004a is measured in Phase 2 and the full set in Polish; a `ModelSourcePort` is added | ports (A15) |
| A8 | Only articles licensed CC-BY or more permissively are committed, recorded in `backend/tests/fixtures/corpus/MANIFEST.toml` (source URL, license, retrieval date, attribution, sha256). Other articles are fetched by `corpus/download.py` into the git-ignored `corpus/external/` | research R16, THIRD_PARTY_LICENSES, quickstart |
| A9 | SC-013 is checked against a hand-annotated **golden set** of 3 scenes; no forced-aligner dependency is added | research R5/R16 |
| A10 | New field `Article.references` (the detected reference or bibliography section). Citations not found there are flagged `unsupported_citation` | data-model, http-api, research R11/R12 |
| A11 | Content blocks containing formulas are marked `has_formula` (math fonts, or ≥ 15 % mathematical characters with at least 3 of them; MathML, TeX and TeX `alt` text in HTML; starting values the tests may recalibrate). Statements citing them are rated **unclear** automatically and, by the owner's follow-up decision, **cannot be accepted**: the user edits, re-sources or removes them (Interpretation 8) | data-model, http-api, llm-outputs, ports, research R11/R12 |
| A12 | **openapi-typescript** (MIT, dev-only) generates the frontend API types | research R13, THIRD_PARTY_LICENSES |
| A13 | The SC-006 evaluation does not use the `gpu` marker. Follow-up (2026-12-15): a third marker, `eval`, for slow tests that need no GPU. SC-006 is marked `eval`: excluded from the default run, run at every checkpoint on any machine. Second follow-up (same day): the SC-022 no-figures video test (T240) is also `eval`; T239 and T280 stay in the default group until timed, and moving them needs the owner's approval | Technical Context (Testing), research R16, quickstart |
| N1 | Number flags (`number_unmatched`) and citation flags (`unsupported_citation`) **cannot be accepted**, because SC-003 requires 0 unmatched numbers in approved scripts and diagrams, and FR-026 forbids citations to works the article does not cite. Accept requests are refused with `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable`. A number flag clears when the number is corrected, the statement is re-sourced to a passage containing it, or the statement is removed; a citation flag clears when the citation or the statement is removed | data-model, http-api, research R12, Interpretations 6 and 8 |
| A14, A16 | Remain **owner actions**: the project license and the real hand asset (A14); a subject-matter reviewer for SC-004 and a first-time user for SC-017 (A16) | none |


## Open decisions for the project owner (non-blocking for tasks)

- **Project license** (recommendation: Apache-2.0 for the product, GPL-3.0-or-later for
  `tts-sidecar/`). Needed before the first public release, not before implementation.
- **Hand asset**: an owned photo of a hand holding a marker must be produced (placeholder until the
  Polish phase).
- The committed constitution file still contains its Sync Impact Report comment. It does not affect
  this plan; remove it in a separate constitution housekeeping commit if desired.

## Project Structure

### Documentation (this feature)

```text
specs/001-paper-to-whiteboard-video/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── http-api.md      # UI ↔ backend API
│   ├── ports.md         # internal module boundaries
│   ├── llm-outputs.md   # structured model outputs
│   └── visual-spec.md   # visual specs, timing, encoding settings
├── checklists/requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks; not created here)
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml
├── models.lock                  # fixed model sources, digests, checksums, sizes, licenses
├── .importlinter                # layering contract (Principle IV)
├── src/rwb/
│   ├── domain/                  # pure: models, approvals, durations, checks, timing, cues, cache keys
│   ├── application/             # use cases, job orchestration, prompts/ (versioned)
│   ├── ports/                   # Protocols (contracts/ports.md)
│   ├── adapters/
│   │   ├── storage_sqlite/      # repositories, migrations
│   │   ├── blobstore_fs/
│   │   ├── fetch_http/          # safe fetcher, SSRF, robots (R10)
│   │   ├── extract_pdf/         # child-process PDF extraction (R11)
│   │   ├── extract_html/        # trafilatura + generic metadata (R11)
│   │   ├── llm_ollama/
│   │   ├── speech_piper/        # sidecar client
│   │   ├── render_skia/         # whiteboard renderer (R6)
│   │   ├── encode_ffmpeg/
│   │   ├── model_setup/         # consent, download, verify (R3)
│   │   └── system_probe/        # hardware check (R14)
│   ├── worker/                  # heavy/light lanes, supervisor (R8)
│   ├── api/                     # FastAPI routers, SSE, local-server guards
│   ├── observability/           # JSON logging, redaction, diagnostics export
│   └── main.py                  # `rwb` launcher
└── tests/
    ├── unit/  integration/  contract/  eval/   # eval: evaluation suites, marked eval (slow, CPU) or gpu (models)
    └── fixtures/                # synthetic pages and PDFs, recorded LLM replies, corpus/ (openly licensed articles + MANIFEST.toml)

tts-sidecar/                     # GPL-3.0-or-later; own pyproject and LICENSE; Piper v1.9.1
├── pyproject.toml
├── LICENSE
└── src/rwb_tts_sidecar/

frontend/
├── package.json  next.config.ts (output: 'export')
├── src/app/                     # screens: projects, system/setup, article, script, storyboard, render, queue
├── src/components/
├── src/lib/api/                 # types generated from the backend OpenAPI schema
└── tests/  e2e/

assets/
├── illustrations/tabler/        # curated MIT icons + keywords index
├── hand/                        # hand PNG + tip-anchor metadata (placeholder until Polish)
└── fonts/                       # Kalam, Atkinson Hyperlegible (OFL)

THIRD_PARTY_LICENSES.md
```

**Structure Decision**: Web application layout (backend + frontend). Two additions are justified by
the constitution: `tts-sidecar/` keeps GPL code out of the product process (Principle II), and
`assets/` holds licensed bundled assets (FR-044). Business logic lives only in
`backend/src/rwb/domain` and `application`.

## Delivery phases

One git branch per phase, created from `main` and merged after its checkpoint passes (checkpoints
are in [quickstart.md](quickstart.md#checkpoint-validations)). Every phase includes its own
automated tests; nothing is deferred to Polish. Phases after Foundational follow spec priority.

| # | Branch | Scope | Key requirements | Tests in the phase | Checkpoint (merge gate) |
|---|---|---|---|---|---|
| 0 | `001-phase-0-setup` | Repo skeleton, tooling (uv, ruff, mypy, pytest, import-linter, Next.js static export, Vitest, Playwright), `models.lock` skeleton, licensing doc process, CI-equivalent local script | Principle II, IV | Empty suites run; layering contract active | All tools run green; license table matches dependencies |
| 1 | `001-phase-1-foundational` | Domain base types; SQLite schema + migrations; blob store; cache keys; job queue (lanes, units, held/interrupted, resume, invalidation) + worker supervisor + SSE; model setup (consent, Ollama pull + digest pin, voice download with Range/sha256); system probe; logging + redaction + diagnostics; local-server guards; UI shell (system, setup, queue screens) | FR-005, FR-005a, FR-060, FR-061, NFR-001a, NFR-005–007, NFR-011 | Unit (queue state machine, cache keys, redaction), integration (worker crash/resume, downloader resume and checksum failure, Host/Origin guard), contract (repos, ports with fakes) | Quickstart "Foundational" 1–5 |
| 2 | `001-phase-2-us1-script` | PDF upload + validation + extraction to Article (incl. reference list and formula marking); fact extraction, quote verification, analysis; script generation, edits (409 confirm for running jobs), section regeneration, number + citation + meaning checks, approvals, script export; traceability view | FR-001–004, 006, 011–015, 017–019, 021–033, 062–064 | **PDF extraction** (fixture set), quote matcher, number and citation checks, formula rule, duration rules, approval gates, **script generation** with fake LLM; SC-006 eval (`eval` marker); `gpu` eval for SC-003/004a/018; SC-004 reviewer protocol | Quickstart "User Story 1"; SC-006 and SC-018 measured |
| 3 | `001-phase-3-us2-storyboard` | Storyboard generation (partition), visual spec + layout, illustration library + sanitizer, scene editing/reorder/add/remove, relink to a re-approved script, scene regeneration, stills, storyboard approval | FR-034–042, 040a, 043, 044 | **Storyboard validation** (partition, unsourced values, blockers), layout and sanitizer tests, still rendering golden images; `gpu` SC-019 | Quickstart "User Story 2" |
| 4 | `001-phase-4-us3-video` | Piper sidecar + alignments; **Generate audio** step (scene audio, cues, timing plans) separate from rendering; Skia renderer (strokes, text, hand, transitions); FFmpeg segments; concat + mux; attribution; preview/final; SRT | FR-045–059, 064, 065; SC-011–014, 020–022 | **Audio timing** (alignment to words, cue rules, SC-013 golden-set check), timing planner property tests, **rendering** (frame-exact golden frames, ffprobe asserts), no-figure check; `gpu` SC-001, SC-020/021, SC-013 drift check | Quickstart "User Story 3"; SC-001 acceptance run |
| 5 | `001-phase-5-us4-rebuild-resume` | Per-scene invalidation surfaced in UI, single-scene re-export path, resume dialog (interrupted first, held in order), cancellation UX, disk-full and GPU out-of-memory handling | FR-058, FR-061, NFR-004; SC-015, SC-016 | Cache-hit assertions per scene, kill-and-resume integration tests at every step type, disk-full simulation | Quickstart "User Story 4" |
| 6 | `001-phase-6-us5-urls` | URL intake (no project until every check passes), safe fetcher, robots, access checks, HTML extraction to Article, full-text-PDF offer at intake, figure fetching, re-fetch as new version | FR-007–011, 013, 016, 020, 021, 022; NFR-008, NFR-009; SC-002, 005, 007–010 | **HTML extraction** on a fixture corpus (no network), SSRF/redirect/robots matrix with injected resolver, paywall and listing fixtures, no-domain-names test; manual live-site run for SC-005 | Quickstart "User Story 5" |
| 7 | `001-phase-7-polish` | Real hand asset, accessibility and empty states, full SC sweep, benchmark report, license table finalized, diagnostics review | SC-017 and the full sweep | Full suites + `gpu` sweep; Playwright acceptance flows | Quickstart "Polish" |

**Ordering note**: User Story 5 is last per spec priority (P5), but the fetcher is a security
boundary. Its module is built test-first in Phase 6 and nothing earlier touches the network except
model setup, which uses only fixed sources.

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Piper alignments are marked experimental | SC-013 | Sentence-level synthesis gives exact sentence starts; phoneme-count fallback; evaluation test fails if the error exceeds 0.25 s |
| 8 GB video memory is tight with a desktop running | SC-018 to SC-021 | Load probe warns on CPU offload; `num_ctx` 8192 with map-reduce prompts; benchmark records `size_vram` |
| Ollama tag digest changes upstream | Model setup fails closed | Digest pin plus the documented fallback (pinned GGUF import, R3) |
| Meaning check quality (SC-004a ≥ 80 %) | Accuracy | Seeded evaluation set at the Phase 2 checkpoint; prompt iteration; optional dedicated NLI model only via a plan amendment |
| Generic HTML extraction quality varies by site | SC-005 | Multiple generic metadata standards; meaningful-article check; quality measured on 20 articles from 10+ sites |
| Hand asset not yet available | SC-001 visual realism | Placeholder in development; asset is a Polish checkpoint item |

## Complexity Tracking

No constitution violations. The extra runtime pieces (worker process, GPL speech sidecar, external
Ollama service) are required by the constitution and spec (Principles II and IV, FR-005a) and are
not deviations.
