---
description: "Task list for the Article to Whiteboard Video MVP"
---

# Tasks: Article to Whiteboard Video (MVP)

**Input**: Design documents from `specs/001-paper-to-whiteboard-video/`: [plan.md](plan.md),
[spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md),
[contracts/](contracts/), [quickstart.md](quickstart.md); constitution v1.1.0.

**Source of truth**: the constitution, spec and plan. This file does not change them. Where they
leave a gap or conflict, the affected tasks point to [Resolved issues](#resolved-issues) (decided by
the owner on 2026-12-15) or, for the remaining owner actions, to [Open issues](#open-issues).

**Tests**: Required by constitution Principle V and the delivery plan. Each phase has its own tests,
written **before** the code they cover and run to confirm they **fail first**. This is mandatory for
the security boundaries: local-server guards (Phase 1), upload validation (Phase 2), SVG
sanitization (Phase 3), URL fetcher, SSRF, redirects, robots.txt and limits (Phase 6).

**Phases**: exactly the 8 delivery phases in [plan.md](plan.md#delivery-phases), in order, one git
branch each. Each phase starts by creating its branch from an up-to-date `main` and ends with a
checkpoint task that runs its tests and the matching
[quickstart checkpoint](quickstart.md#checkpoint-validations) and reports the results. **Merging into
`main` is not a task**: it happens only after the owner approves the checkpoint report.

## Format: `- [ ] T### [P?] [Story?] Description — Refs`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task).
- **[US1]–[US5]**: user-story label, used only in the user-story phases (Phases 2–6).
- **Refs**: the requirement IDs (FR, NFR, SC) or constitution principles the task implements or
  tests. Constrained fields are cited as `data-model.md Entity.field`.
- **Test groups** (pytest markers, registered with `--strict-markers`):
  - **default** (no marker): fast tests, run after every change: `pytest`, which `addopts` makes
    equal to `pytest -m "not eval and not gpu"`;
  - **`eval`**: slow evaluations that need no GPU (`@pytest.mark.eval`), run at every phase
    checkpoint on any machine, with or without a GPU;
  - **`gpu`**: evaluation and benchmark tests that need the benchmark machine: its GPU, Ollama or
    an installed model (the language model or the voice; for example the SC-013 drift check needs
    only the installed voice) (`@pytest.mark.gpu`). They run at the checkpoint of the phase the
    plan assigns them to, on the benchmark machine.

  Evaluation tests live in `backend/tests/eval/`. Every checkpoint runs `scripts/check.sh --eval`
  (the default suite plus `eval`), plus the `gpu` tasks the plan assigns to that phase.

## Path conventions

Paths follow [plan.md § Project Structure](plan.md#project-structure): `backend/src/rwb/…`,
`backend/tests/{unit,integration,contract,eval,fixtures}/`, `tts-sidecar/`, `frontend/`, `assets/`.
Where the plan names a directory but not a file, the tasks name the file. Choices the plan leaves
open (for example the location of the local check script) were accepted by the owner and are listed
in [Accepted layout and format choices](#accepted-layout-and-format-choices-former-section-b).

---

## Phase 0: Setup — branch `001-phase-0-setup`

**Purpose**: Repository skeleton and tooling: uv, ruff, mypy, pytest, import-linter, Next.js
static export, Vitest and Playwright; a `models.lock` skeleton; the licensing process; and a local
script that does what CI would.

**Independent test**: `scripts/check.sh` passes on a clean checkout: the empty suites run, the
layering contract is active, the frontend builds, and the license table matches the declared
dependencies.

- [ ] T001 Create branch `001-phase-0-setup` from an up-to-date `main` (`git fetch origin && git checkout main && git pull --ff-only origin main && git checkout -b 001-phase-0-setup`); no files change — Refs: Development Workflow

### Tests for Phase 0 (write first, confirm they fail)

- [ ] T002 [P] Write a smoke test that imports `rwb` and every layer subpackage (`domain`, `application`, `ports`, `adapters.*`, `worker`, `api`, `observability`) in `backend/tests/unit/test_package_layout.py` — Refs: Principle IV
- [ ] T003 [P] Write a layering test that runs the import-linter contracts programmatically and fails if `backend/.importlinter` is missing, has no contracts, or is broken, in `backend/tests/contract/test_layering.py` — Refs: Principle IV
- [ ] T004 [P] Write a test-harness test asserting that the default `pytest` run deselects the `eval` and `gpu` markers, that a test with an unregistered marker fails the run (strict markers), and that a socket connection to a non-loopback address raises during tests, in `backend/tests/unit/test_test_harness.py` — Refs: NFR-001, Principle V
- [ ] T005 [P] Write a Vitest smoke test that renders the root layout and asserts `<html lang="en" dir="ltr">`, in `frontend/tests/layout.test.tsx` — Refs: NFR-010
- [ ] T006 [P] Write a license-table test asserting that every dependency declared in `backend/pyproject.toml`, `tts-sidecar/pyproject.toml` and `frontend/package.json` has a row in `THIRD_PARTY_LICENSES.md`, in `backend/tests/contract/test_license_table.py` — Refs: Principle II, FR-044

### Implementation for Phase 0

- [ ] T007 Record the dev and test tools in the dev table of `THIRD_PARTY_LICENSES.md` **before** adding them: pytest, Hypothesis (MPL-2.0, test-only), ruff, mypy, import-linter, TypeScript, Next.js, React, Vitest, Testing Library, Playwright. Confirm each license against its source and mark it `verified` — Refs: Principle II, FR-044
- [ ] T008 Create `backend/pyproject.toml`: Python 3.12, uv project, package `rwb` under `src/`, console script `rwb = rwb.main:run`; a dev group with pytest, hypothesis, ruff, mypy and import-linter; ruff and mypy settings; pytest settings registering the `eval` and `gpu` markers, with `addopts = --strict-markers -m "not eval and not gpu"` — Refs: Principle V
- [ ] T009 Create the package skeleton: `__init__.py` in `backend/src/rwb/` and in `domain/`, `application/`, `application/prompts/`, `ports/`, `worker/`, `api/`, `observability/` and each adapter package (`storage_sqlite`, `blobstore_fs`, `fetch_http`, `extract_pdf`, `extract_html`, `llm_ollama`, `speech_piper`, `render_skia`, `encode_ffmpeg`, `model_setup`, `system_probe`); a stub `backend/src/rwb/main.py` with `run()` — Refs: Principle IV
- [ ] T010 Create `backend/.importlinter` with two contracts. (1) Layers: `rwb.api` / `rwb.worker` → `rwb.application` → `rwb.ports` → `rwb.domain`. (2) Forbidden: `rwb.domain` and `rwb.application` must not import `fastapi`, `starlette`, `sqlalchemy`, `httpx`, `skia`, `PIL`, `rwb.adapters`, `rwb.api` or `rwb.worker` — Refs: Principle IV
- [ ] T011 Create the test tree `backend/tests/{unit,integration,contract,eval,fixtures}/` (each with `__init__.py`) and `backend/tests/conftest.py`: docs for the `eval` and `gpu` markers, and a socket guard that allows loopback only — Refs: NFR-001, Principle V
- [ ] T012 [P] Create the sidecar skeleton: `tts-sidecar/pyproject.toml` (its own uv project, package `rwb_tts_sidecar`, no Piper dependency yet), `tts-sidecar/LICENSE` (full GPL-3.0 text) and `tts-sidecar/src/rwb_tts_sidecar/__init__.py` — Refs: Principle II
- [ ] T013 [P] Create `frontend/package.json` (Next.js, React, TypeScript; every script prefixed with `NEXT_TELEMETRY_DISABLED=1`), `frontend/next.config.ts` (`output: 'export'`, unoptimized images, no remote patterns) and `frontend/tsconfig.json` — Refs: Principle II, NFR-001, NFR-003
- [ ] T014 Create `frontend/src/app/layout.tsx` (`lang="en"`, `dir="ltr"`, no remote fonts) and a placeholder `frontend/src/app/page.tsx` — Refs: NFR-010
- [ ] T015 [P] Configure Vitest and Testing Library in `frontend/vitest.config.ts` and `frontend/tests/setup.ts` — Refs: Principle V
- [ ] T016 [P] Configure Playwright in `frontend/playwright.config.ts` with a smoke spec `frontend/e2e/smoke.spec.ts` that loads the built static export — Refs: Principle V
- [ ] T017 [P] Create the `backend/models.lock` skeleton: TOML `[[model]]` entries for `llm:qwen3:8b-q4_K_M` and `voice:en_US-ljspeech-high` with the fields `id`, `kind`, `source`, `revision`, `digest`/`sha256`, `size_bytes`, `license` (values are filled in T086) — Refs: NFR-001a
- [ ] T018 [P] Create the root `.gitignore`: virtual environments, `node_modules/`, `frontend/.next/`, `frontend/out/`, local data directories, caches — Refs: Principle VI
- [ ] T019 Implement `scripts/check_licenses.py`, which reads the three dependency manifests and `THIRD_PARTY_LICENSES.md` and lists missing rows (used by T006) — Refs: Principle II, FR-044
- [ ] T020 Implement `scripts/check.sh`, the local CI-equivalent: `ruff`, `mypy`, `lint-imports`, `pytest` (the default suite, excluding `eval` and `gpu`), `check_licenses.py`, `npm --prefix frontend test`, `npm --prefix frontend run build`. The `--eval` option also runs `pytest -m eval` after the default suite and treats "no tests collected" as a pass, so it works in phases that have no `eval` tests yet — Refs: Principle V

### Checkpoint for Phase 0

- [ ] T021 Run `scripts/check.sh --eval` and the [quickstart "Setup" checkpoint](quickstart.md#setup); report the actual results (including failures) and stop for owner approval before any merge — Refs: Principle V, Development Workflow

---

## Phase 1: Foundational — branch `001-phase-1-foundational`

**Purpose**:
- Domain base types.
- SQLite schema and migrations; blob store; cache keys.
- Job queue: lanes, units, held/interrupted states, resume, invalidation; worker supervisor; server-sent events.
- Model setup: consent, Ollama pull with digest pin, voice download with Range/sha256.
- System probe.
- Logging, redaction and diagnostics.
- Local-server guards.
- UI shell with the system, setup and queue screens.

**Independent test**: quickstart "Foundational" checks 1–5 pass using fake heavy jobs and fake
model registries (no GPU, no internet).

**⚠️ Blocks every user-story phase.**

- [ ] T022 Create branch `001-phase-1-foundational` from an up-to-date `main` (after the Phase 0 merge); no files change — Refs: Development Workflow

### Tests for Phase 1 (write first, confirm they fail)

- [ ] T023 [P] Unit tests for canonical JSON (sorted keys, no extra whitespace), sha256 helpers and UUIDv7 ordering, in `backend/tests/unit/test_hashing_ids.py` — Refs: Principle IV
- [ ] T024 [P] Unit tests for cache keys (`data-model.md CacheEntry.cache_key`; research R9), in `backend/tests/unit/test_cache_keys.py`:
  - same inputs give the same key;
  - changing `kind`, `schema_version`, `engine_versions`, `inputs` or `params` changes the key;
  - input order does not matter.

  Refs: Principle IV, FR-058
- [ ] T025 [P] Unit tests for the job state machine (`data-model.md Job.state`), in `backend/tests/unit/test_job_states.py`:
  - every allowed transition succeeds and every forbidden one is rejected;
  - on restart `queued → held` and `running → interrupted`;
  - `held → cancelled` with reason "not resumed".

  Refs: FR-005a, FR-061
- [ ] T026 [P] Unit tests for queue policy (`data-model.md Job.lane`, `Job.queue_seq`, `Job.kind`), in `backend/tests/unit/test_queue_policy.py`:
  - the heavy lane has one slot across all projects, and the light lane is independent of it;
  - FIFO by `queue_seq`, with queue positions computed;
  - resume order puts interrupted jobs ahead of held ones and keeps the original order.

  Refs: FR-005a, FR-061
- [ ] T027 [P] Unit tests for dependency invalidation (`data-model.md Job.inputs`), in `backend/tests/unit/test_invalidation.py`:
  - editing an input artifact cancels queued dependent jobs and produces a user message;
  - a running dependent job is not cancelled without confirmation: the decision names the running job, so the API can answer `409 running_job_conflict`, and with `confirm=true` it is cancelled ([Resolved issue A4](#resolved-issues)).

  Refs: FR-005a, FR-003
- [ ] T028 [P] Unit tests for step-status derivation (`StepStatus` in [contracts/http-api.md](contracts/http-api.md)), in `backend/tests/unit/test_step_status.py`: `not_started`, `queued` with position, `running` with progress, `completed`, `failed`, `needs_reapproval` — Refs: FR-005
- [ ] T029 [P] Unit tests for the hardware rules (`data-model.md SystemCheck.unavailable_steps`; research R14), in `backend/tests/unit/test_system_rules.py`:
  - RAM ≥ 16 GB, free disk ≥ 30 GB, GPU VRAM ≥ 7.5 GB;
  - partial CPU offload (`size_vram < size`) gives a warning;
  - the steps that cannot run are listed;
  - light-lane steps stay available.

  Refs: NFR-011
- [ ] T030 [P] Unit tests for model install states (`data-model.md ModelInstall.state`, `ModelInstall.consent_at`, `ModelInstall.bytes_done`), in `backend/tests/unit/test_model_install.py`:
  - no download state is reachable without `consent_at`;
  - a checksum mismatch leads to `failed`;
  - resume starts from `bytes_done`.

  Refs: NFR-001a
- [ ] T031 [P] Unit tests for log redaction, in `backend/tests/unit/test_redaction.py`:
  - the data directory, the home directory and any other absolute path become placeholders;
  - HTTP header values are dropped;
  - user-facing error messages contain no path.

  Refs: NFR-006, NFR-007
- [ ] T032 [P] Unit tests for `models.lock` parsing, in `backend/tests/unit/test_models_lock.py`:
  - required fields are present;
  - sources outside the fixed set (Ollama registry, pinned Hugging Face revision) are rejected;
  - sha256 and digest formats are checked.

  Refs: NFR-001a
- [ ] T033 [P] Storage-port contract suite, parametrized over the in-memory fakes and the SQLite/filesystem adapters, in `backend/tests/contract/test_storage_ports.py`:
  - BlobStore: put/open, never overwrites;
  - CacheIndex: get/put;
  - JobRepository: enqueue, `claim_next(lane)`, update progress, mark states, queries for held and interrupted jobs;
  - ProjectRepository;
  - ModelInstallRepository.

  Refs: FR-060, Principle IV
- [ ] T034 [P] API contract test for the Phase 1 endpoints of [contracts/http-api.md](contracts/http-api.md) (paths, methods, status codes, error envelope): system, setup and diagnostics; `GET /api/jobs`, `POST /api/jobs/{job_id}/cancel`, `GET /api/jobs/pending-resume` and `POST /api/jobs/resume`; and the events `job.progress`, `job.state`, `queue.changed`, `artifact.changed` and `system.changed`. `GET /api/jobs/{job_id}` and the intake events arrive in Phase 6 and are tested by T315. Uses the generated OpenAPI schema, in `backend/tests/contract/test_api_foundational.py` — Refs: FR-005, NFR-001a, NFR-006
- [ ] T035 [P] **Security boundary**: integration tests for the local-server guards, in `backend/tests/integration/test_local_server_guards.py`. Must fail before T091 is started.
  - A wrong `Host` returns 421.
  - A non-GET request without a matching `Origin` or `X-RWB-Token` returns 403.
  - The token cookie is `SameSite=Strict`.
  - The server binds only to `127.0.0.1`.

  Refs: NFR-007, Principle VI
- [ ] T036 [P] Integration test for SQLite migrations, in `backend/tests/integration/test_sqlite_migrations.py`:
  - upgrade from an empty database to head;
  - WAL mode is on;
  - each repository write is one transaction.

  Refs: FR-060
- [ ] T037 [P] Integration test for worker crash and resume (`data-model.md JobUnit.state`), in `backend/tests/integration/test_worker_resume.py`:
  - kill the worker process during a fake heavy job: the job becomes `interrupted`;
  - nothing restarts on its own;
  - **Resume** skips the units that are already done.

  Refs: FR-061, Principle IV
- [ ] T038 [P] Integration test for an app restart with waiting jobs, in `backend/tests/integration/test_restart_queue.py`:
  - queued jobs become `held`;
  - `/api/jobs/pending-resume` lists interrupted jobs first, then held jobs in their original order;
  - resuming a subset keeps their order;
  - discarded jobs become `cancelled`.

  Refs: FR-005a, FR-061
- [ ] T039 [P] Integration test for heavy-lane exclusivity, in `backend/tests/integration/test_heavy_lane.py`:
  - three fake heavy jobs in two projects: one runs and the others show queue positions;
  - a light job runs meanwhile;
  - project and queue reads respond in ≤ 1 s while the heavy job runs.

  Refs: FR-005a, NFR-005
- [ ] T040 [P] Integration test for cancellation, in `backend/tests/integration/test_cancel.py`:
  - a queued and a running fake job are both cancelled;
  - the running job's child process is terminated;
  - completed units are kept.

  Refs: FR-005
- [ ] T041 [P] Integration test for server-sent events, in `backend/tests/integration/test_events_sse.py`: `job.progress` arrives at least every 2 s (requirement: 5 s), and `job.state` and `queue.changed` are emitted — Refs: NFR-005, FR-005
- [ ] T042 [P] Integration test for the voice downloader against a local fake file server, in `backend/tests/integration/test_voice_download.py`:
  - an interrupted download resumes with HTTP Range, without re-downloading completed files;
  - a sha256 mismatch deletes the file and reports it;
  - files are renamed into place only after verification;
  - only `models.lock` sources are contacted.

  Refs: NFR-001a
- [ ] T043 [P] Integration test for Ollama model setup against a fake Ollama API, in `backend/tests/integration/test_ollama_setup.py`:
  - no pull before consent;
  - pull progress is reported;
  - the installed manifest digest is compared with the pin;
  - on mismatch the model is deleted (`/api/delete`) and "model source changed" is reported.

  Refs: NFR-001a
- [ ] T044 [P] Integration test for the start-up integrity check, in `backend/tests/integration/test_integrity_check.py`:
  - a missing or mismatching model marks the dependent steps unavailable, with a pointer to setup;
  - light-lane steps stay available, including when setup was declined.

  Refs: NFR-001a, NFR-011
- [ ] T045 [P] Integration test for the system probe with simulated outputs, in `backend/tests/integration/test_system_probe.py`: no GPU, low RAM, low disk, Ollama unreachable, FFmpeg without `libx264`, partial offload — Refs: NFR-011
- [ ] T046 [P] Integration test for logging and diagnostics, in `backend/tests/integration/test_logging_diagnostics.py`:
  - every job unit logs `stage`, `project_id`, `job_id`, `unit`, `duration_ms`, `outcome`, `error_code`;
  - no absolute path appears in the logs;
  - the diagnostics zip holds only redacted logs and the system report.

  Refs: NFR-006, NFR-007
- [ ] T047 [P] Integration test for offline start-up, in `backend/tests/integration/test_offline_startup.py`:
  - the Ollama client refuses non-loopback base URLs;
  - app start-up makes no non-loopback connection.

  Refs: NFR-001, NFR-003
- [ ] T048 [P] Vitest test for the queue screen, in `frontend/tests/queue.test.tsx`: states and queue positions, cancel buttons, and the pending-resume list with resume/discard — Refs: FR-005, FR-005a, FR-061
- [ ] T049 [P] Vitest test for the setup screen, in `frontend/tests/setup.test.tsx`: each model's name, size, license and source are listed, and no download request is sent before consent — Refs: NFR-001a
- [ ] T050 [P] Vitest test for the system screen, in `frontend/tests/system.test.tsx`: the check results and the unavailable steps are shown — Refs: NFR-011
- [ ] T051 [P] Playwright test against the backend with fake adapters, in `frontend/e2e/setup.spec.ts`: declining setup sends no download request; accepting shows progress — Refs: NFR-001a

### Implementation for Phase 1

- [ ] T052 Record FastAPI, Starlette, Uvicorn, Pydantic, SQLAlchemy, Alembic, httpx/httpcore, psutil and nvidia-ml-py in `THIRD_PARTY_LICENSES.md` (confirm each and mark `verified`), then add them to `backend/pyproject.toml`. Re-confirm the dev-only openapi-typescript row (MIT, recorded 2026-12-15; decision A12) before T093 adds it to `frontend/package.json` — Refs: Principle II, FR-044
- [ ] T053 [P] Canonical JSON and sha256 helpers in `backend/src/rwb/domain/hashing.py`; UUIDv7 generator in `backend/src/rwb/domain/ids.py` — Refs: Principle IV
- [ ] T054 [P] `Clock`, `IdGenerator` and `CancelToken` protocols in `backend/src/rwb/ports/runtime.py` — Refs: Principle IV
- [ ] T055 [P] Error-code catalogue from [contracts/http-api.md § Errors](contracts/http-api.md#errors): code, HTTP status (or job error), fixed path-free message, hint, including the job error codes `llm_output_invalid` and `gpu_out_of_memory`. In `backend/src/rwb/domain/errors.py` — Refs: FR-011, NFR-007
- [ ] T056 [P] `Project` entity and stage enum (`data-model.md Project.title`, `Project.target_length_s`, `Project.current_source_id` / `analysis_id` / `script_id` / `storyboard_id`, `Project.stage`, `Project.deleted_at`) in `backend/src/rwb/domain/project.py` — Refs: FR-001, FR-002, FR-027
- [ ] T057 `Job` and `JobUnit` with kinds, lanes and the state machine (`data-model.md Job.kind`, `Job.lane`, `Job.state`, `Job.queue_seq`, `Job.project_id` (null for model setup and system-check jobs and for a new URL's intake job until it is accepted; a re-fetch intake's job carries its project), `Job.cancel_requested`, `Job.inputs`, `Job.params`, `Job.progress`, `Job.error_code`, `Job.error_message` (path-free), `JobUnit.unit_key`, `JobUnit.state`) in `backend/src/rwb/domain/jobs.py` — Refs: FR-005, FR-005a, FR-061
- [ ] T058 Queue policy in `backend/src/rwb/domain/queue_policy.py`: claim order, queue positions, resume ordering, invalidation decisions — Refs: FR-005a, FR-061
- [ ] T059 [P] Step-status derivation in `backend/src/rwb/domain/step_status.py` — Refs: FR-005
- [ ] T060 [P] Cache-key function and the `Blob`/`CacheEntry` types (`data-model.md Blob.hash`, `CacheEntry.cache_key`, `CacheEntry.engine_versions`) in `backend/src/rwb/domain/caching.py` — Refs: Principle IV, FR-058
- [ ] T061 [P] `SystemCheck` model and hardware rules (`data-model.md SystemCheck.unavailable_steps`) in `backend/src/rwb/domain/system.py` — Refs: NFR-011
- [ ] T062 [P] `ModelInstall` model and transitions (`data-model.md ModelInstall.model_id`, `ModelInstall.source`, `ModelInstall.expected_digest`, `ModelInstall.license`, `ModelInstall.size_bytes`, `ModelInstall.state`, `ModelInstall.consent_at`, `ModelInstall.bytes_done`, `ModelInstall.verified_at`) in `backend/src/rwb/domain/model_install.py` — Refs: NFR-001a
- [ ] T063 Storage ports in `backend/src/rwb/ports/storage.py`: `ProjectRepository`, `JobRepository`, `CacheIndex`, `BlobStore`, `ModelInstallRepository` — Refs: Principle IV
- [ ] T064 [P] Ports in two files: `SystemProbePort` in `backend/src/rwb/ports/system_probe.py`, and a model-source port (pull, verify, delete, download) in `backend/src/rwb/ports/model_source.py` (see [Resolved issue A15](#resolved-issues)) — Refs: NFR-011, NFR-001a
- [ ] T065 SQLite engine (WAL, one session per transaction) in `backend/src/rwb/adapters/storage_sqlite/db.py` — Refs: FR-060
- [ ] T066 Alembic environment and migration `0001` (projects, jobs, job_units, blobs, cache_entries, model_installs) in `backend/src/rwb/adapters/storage_sqlite/migrations/` — Refs: FR-060
- [ ] T067 SQLite `JobRepository` with an atomic `claim_next(lane)` in `backend/src/rwb/adapters/storage_sqlite/jobs_repo.py` — Refs: FR-005a, FR-060
- [ ] T068 SQLite `ProjectRepository`, `CacheIndex` and `ModelInstallRepository` in `backend/src/rwb/adapters/storage_sqlite/repos.py` — Refs: FR-060
- [ ] T069 [P] Filesystem blob store in `backend/src/rwb/adapters/blobstore_fs/blobstore.py`: files at `blobs/sha256/<2>/<62>`, written to a temp file, fsynced and renamed, never overwritten — Refs: Principle IV, FR-059
- [ ] T070 [P] In-memory fakes for every storage port in `backend/src/rwb/adapters/fakes/storage.py` — Refs: Principle IV, Principle V
- [ ] T071 [P] JSON-lines logger (context fields, daily rotation in the data directory) in `backend/src/rwb/observability/logging.py` — Refs: NFR-006
- [ ] T072 [P] Redaction filter in `backend/src/rwb/observability/redaction.py` — Refs: NFR-006, NFR-007
- [ ] T073 Diagnostics export (zip of redacted logs plus the system report) in `backend/src/rwb/observability/diagnostics.py` — Refs: NFR-006
- [ ] T074 Job use cases in `backend/src/rwb/application/jobs.py`: enqueue, cancel, list with positions, pending-resume, resume/discard, invalidate on edit; cancel sets `Job.cancel_requested` (`data-model.md Job.cancel_requested`) — Refs: FR-005, FR-005a, FR-061
- [ ] T075 Worker lane loop in `backend/src/rwb/worker/runner.py`:
  - claims heavy (one slot) and light jobs;
  - executes units and skips those already done whose cache entry exists;
  - checks the cancel flag between units;
  - writes progress at least every 2 s.

  Refs: FR-005a, FR-061, NFR-005
- [ ] T076 Handler registry with fake heavy and light handlers (registered only in test mode) in `backend/src/rwb/worker/handlers.py` — Refs: Principle V
- [ ] T077 Worker supervisor in `backend/src/rwb/worker/supervisor.py`:
  - starts the worker process;
  - applies the start-up rule (`running → interrupted`, `queued → held`);
  - restarts a crashed worker idle;
  - terminates child processes on cancel.

  Refs: FR-061, FR-005a
- [ ] T078 [P] `models.lock` loader and validator in `backend/src/rwb/adapters/model_setup/lockfile.py` — Refs: NFR-001a
- [ ] T079 [P] Voice downloader in `backend/src/rwb/adapters/model_setup/downloader.py`: httpx with `trust_env=False`, pinned-revision URL, Range resume, sha256 check, atomic rename, delete on mismatch — Refs: NFR-001a
- [ ] T080 [P] Ollama HTTP client in `backend/src/rwb/adapters/llm_ollama/client.py`: loopback-only base URL; `pull`, `show`, `tags`, `delete`, `ps`, `version` — Refs: NFR-001, NFR-001a, NFR-003
- [ ] T081 Ollama install in `backend/src/rwb/adapters/model_setup/ollama_install.py`: pull, compare the installed digest with the pin, delete on mismatch — Refs: NFR-001a
- [ ] T082 Model setup use cases in `backend/src/rwb/application/model_setup.py`:
  - list the models from the lock file with their state;
  - record consent;
  - run the `model_setup` job (light lane, one unit per file);
  - run the start-up integrity check.

  Refs: NFR-001a
- [ ] T083 [P] System probe adapter in `backend/src/rwb/adapters/system_probe/probe.py`:
  - RAM and disk via psutil; GPU via NVML;
  - Ollama version and reachability;
  - `ffmpeg -encoders` (looking for `libx264` and `aac`);
  - sidecar version, or "not installed";
  - load probe through `/api/ps`.

  Refs: NFR-011
- [ ] T084 System check use case in `backend/src/rwb/application/system_check.py`:
  - runs the probe as a `system_check` job in the light lane (`data-model.md Job.kind`);
  - computes the unavailable steps;
  - refuses GPU-dependent jobs with `hardware_insufficient` before they start.

  Refs: NFR-011
- [ ] T085 [P] Fakes for the Ollama API and the model file server, used by the tests and the e2e mode, in `backend/src/rwb/adapters/fakes/model_source.py` — Refs: Principle V, NFR-001a
- [ ] T086 Fill `backend/models.lock` with the pinned values, looked up at adoption and recorded with the lookup date:
  - registry source and manifest digest for `qwen3:8b-q4_K_M`;
  - Hugging Face revision commit, sha256 and size of `en_US-ljspeech-high.onnx` and `.onnx.json`;
  - licenses;
  - minimum Ollama version.

  Refs: NFR-001a
- [ ] T087 App factory in `backend/src/rwb/api/app.py`:
  - data directory `$XDG_DATA_HOME/research-whiteboard/`;
  - serves the static export from the same origin;
  - error-envelope handler in `backend/src/rwb/api/errors.py`.

  Refs: NFR-007
- [ ] T088 [P] Routers for system, setup and diagnostics in `backend/src/rwb/api/routers/system.py` — Refs: NFR-011, NFR-001a, NFR-006
- [ ] T089 [P] Jobs router (list with positions, cancel, pending-resume, resume) in `backend/src/rwb/api/routers/jobs.py` — Refs: FR-005, FR-005a, FR-061
- [ ] T090 [P] Server-sent events router (`job.progress`, `job.state`, `queue.changed`, `artifact.changed`, `system.changed`) in `backend/src/rwb/api/routers/events.py` — Refs: NFR-005
- [ ] T091 Middleware in `backend/src/rwb/api/guards.py`: Host allowlist, `Origin` check, per-launch `X-RWB-Token` cookie and header — Refs: NFR-007, Principle VI
- [ ] T092 Launcher in `backend/src/rwb/main.py`:
  - binds `127.0.0.1` on a configurable port;
  - runs migrations;
  - starts the supervisor;
  - opens the browser;
  - a `--fake-adapters` mode for e2e tests.

  Refs: NFR-001
- [ ] T093 API client in `frontend/src/lib/api/client.ts` (token header, error envelope). Types in `frontend/src/lib/api/types.ts` are generated with openapi-typescript (dev-only; decision A12) by a `gen:api` script in `frontend/package.json`, from the schema printed by `rwb --dump-openapi` (added to `backend/src/rwb/main.py`) — Refs: Principle IV
- [ ] T094 [P] Server-sent events hook in `frontend/src/lib/api/events.ts` — Refs: NFR-005
- [ ] T095 [P] App shell and navigation in `frontend/src/components/AppShell.tsx`, mounted in `frontend/src/app/layout.tsx` — Refs: NFR-010
- [ ] T096 [P] System screen in `frontend/src/app/system/page.tsx` — Refs: NFR-011
- [ ] T097 [P] Model setup screen with the consent step in `frontend/src/app/setup/page.tsx` — Refs: NFR-001a
- [ ] T098 [P] Queue screen with the pending-resume list in `frontend/src/app/queue/page.tsx`, plus `frontend/src/components/JobStatus.tsx` — Refs: FR-005, FR-005a, FR-061

### Checkpoint for Phase 1

- [ ] T099 Run `scripts/check.sh --eval`, `npm --prefix frontend run e2e` and quickstart "Foundational" checks 1–5. Check 4 covers light-lane availability only; upload is re-checked at Phase 2 ([Resolved issue A6](#resolved-issues)). Report the results and stop for owner approval before any merge — Refs: FR-005, FR-005a, FR-061, NFR-001a, NFR-006, NFR-011

---

## Phase 2: User Story 1 — Approved, traceable narration script (P1) 🎯 First increment — branch `001-phase-2-us1-script`

**Goal**: Upload a PDF and see its metadata and sections. Get an analysis and a script in which
every factual statement is sourced and checked. Edit the script, regenerate one section, and
approve and export it.

**Independent test**: User Story 1 "Independent Test" and quickstart "User Story 1", using the
benchmark PDF and the fake model.

- [ ] T100 [US1] Create branch `001-phase-2-us1-script` from an up-to-date `main` (after the Phase 1 merge); no files change — Refs: Development Workflow

### Fixtures for User Story 1

- [ ] T101 [P] [US1] Fixture PDF generator (reportlab, dev-only) in `backend/tests/fixtures/pdf/make_fixtures.py`. It produces:
  - a valid multi-section paper with headers/footers, figures and tables;
  - a paper without standard section names;
  - a paper with formulas (math fonts and symbols), one paragraph just below and one at the research R11 symbol threshold, and a References section with numbered and author-year entries (decisions A10, A11);
  - an encrypted, a corrupt, an empty and a 101-page file;
  - a file over 50 MB, generated at test time;
  - a scanned-only (image) PDF;
  - a non-English paper.

  Refs: FR-006, FR-012, FR-022, FR-026, FR-025a, SC-010
- [ ] T101a [P] [US1] Corpus manifest test, in `backend/tests/unit/test_corpus_manifest.py` (decision A8):
  - every file under `backend/tests/fixtures/corpus/open/` has an entry in `MANIFEST.toml` with source URL, license, retrieval date, attribution and a matching sha256;
  - every committed file's license is CC-BY or more permissive (CC-BY-4.0, CC-BY-3.0, CC0-1.0, public domain);
  - entries with `committed = false` have no file under `open/`;
  - `backend/tests/fixtures/corpus/external/` is git-ignored.

  Refs: Principle II, Principle VI
- [ ] T101b [US1] Corpus layout (decision A8):
  - `backend/tests/fixtures/corpus/MANIFEST.toml`, the schema with one example entry;
  - `backend/tests/fixtures/corpus/download.py`, which fetches `committed = false` entries one at a time with an honest User-Agent into `corpus/external/` and verifies their sha256;
  - an entry for `backend/tests/fixtures/corpus/external/` in `.gitignore`.

  Refs: Principle II, Principle VI
- [ ] T102 [US1] Benchmark PDF (decision A8): an openly licensed, born-digital paper of 10–12 pages, about 6,000–8,000 words, with 4–6 figures and 1–3 tables. Commit it as `backend/tests/fixtures/corpus/open/benchmark-paper.pdf` and record it in `backend/tests/fixtures/corpus/MANIFEST.toml` — Refs: SC-018, SC-001
- [ ] T102a [US1] SC-006 test set (decision A8):
  - 20 openly licensed, born-digital English PDFs committed under `backend/tests/fixtures/corpus/open/sc006/`, each recorded in `backend/tests/fixtures/corpus/MANIFEST.toml`;
  - the correct answers in `backend/tests/fixtures/eval/sc006_truth.toml`, written by hand from each PDF: title, abstract text, and the presence or absence of each standard section (abstract, introduction, methodology, results, conclusion).

  Refs: SC-006, FR-014, FR-015, Principle II
- [ ] T103 [P] [US1] Recorded model replies for the fake LLM in `backend/tests/fixtures/llm/us1/`: `extract_facts`, `analyze`, `write_script`, `rewrite_section` and `check_support`, including invalid replies for the retry tests and a seeded unsupported sentence — Refs: Principle V, FR-025a
- [ ] T103a [US1] PDF half of the SC-003, SC-004 and SC-004a test set (decisions A7, A8): at least 5 born-digital English PDFs. Openly licensed ones are committed under `backend/tests/fixtures/corpus/open/eval/`; any other is listed with `committed = false` and fetched by `corpus/download.py`. Every article is recorded in `MANIFEST.toml`. T350 completes the set with the HTML half — Refs: SC-003, SC-004, SC-004a, Principle II

### Tests for User Story 1 (write first, confirm they fail)

- [ ] T104 [P] [US1] **Security boundary**: unit tests for upload validation (`data-model.md Source.format`), in `backend/tests/unit/test_upload_validation.py`. Must fail before T149 is started.
  - Rejected: no `%PDF-` magic, corrupt, empty, encrypted, > 50 MB, > 100 pages.
  - Each rejection has its own error code and a path-free message.
  - No project is created.

  Refs: FR-006, NFR-007, SC-010, Principle VI
- [ ] T105 [P] [US1] **Security boundary**: integration test for the upload stream cap, in `backend/tests/integration/test_upload_api.py`. Must fail before T168 is started. A 51 MB multipart body is aborted with `pdf_too_large` before it is fully read, and no temp file is left behind — Refs: FR-006, NFR-007
- [ ] T106 [P] [US1] Unit tests for Article invariants (`data-model.md ContentBlock.char_start`, `ContentBlock.char_end`, `Article.article_text`, `SourceLocation`), in `backend/tests/unit/test_article_model.py`:
  - offsets are contiguous and non-overlapping, and `article_text[start:end] == text`;
  - each block belongs to exactly one section;
  - `PdfLocation.page ≥ 1`.

  Refs: FR-018, FR-019
- [ ] T107 [P] [US1] Unit tests for the meaningful-article check (`data-model.md Article.meaningful_check`), in `backend/tests/unit/test_meaningful_check.py`: ≥ 300 words; ≥ 3 prose paragraphs of ≥ 40 words; link density < 0.3; reason codes such as "looks like a listing page" and "too short" — Refs: FR-017
- [ ] T108 [P] [US1] Unit tests for standard-section classification (`data-model.md Article.standard_sections`), in `backend/tests/unit/test_standard_sections.py`:
  - heading synonyms are recognized;
  - a missing section is reported as `null`;
  - the article's own headings are kept, and no section is invented.

  Refs: FR-015
- [ ] T108a [P] [US1] Unit tests for reference-list detection (`data-model.md Article.references`; decision A10), in `backend/tests/unit/test_reference_list.py`:
  - headings such as References, Bibliography, Works Cited and Literature Cited are classified, with no site or publisher rules;
  - the section is split into entries with offsets;
  - an article without such a section gives `references = null`.

  Refs: FR-026, FR-015
- [ ] T109 [P] [US1] Unit tests for the quote matcher (`data-model.md SourceReference.quote`, `SourceReference.char_start`, `SourceReference.char_end`, `SourceReference.verified`), in `backend/tests/unit/test_quote_match.py`, including Hypothesis tests:
  - normalization: NFKC, ligatures, de-hyphenation, whitespace, quote and dash variants;
  - a match may extend into the neighbouring block;
  - exact offsets are returned.

  Refs: FR-024, SC-003
- [ ] T110 [P] [US1] Unit tests for the number check (`data-model.md StatementChecks.numbers`), in `backend/tests/unit/test_number_check.py`:
  - covers digits, decimals, percentages, ranges, scientific notation, p-values, years, and spelled-out numbers from zero to twenty;
  - rounding is not forgiven (Interpretation 6);
  - a flagged number produces the blocker `number_unmatched`, with `acceptable: false` (decision N1).

  Refs: FR-025, SC-003
- [ ] T111 [P] [US1] Unit tests for the citation check (`data-model.md StatementChecks.citations`; decision A10), in `backend/tests/unit/test_citation_check.py`:
  - author-year, `[n]` and DOI patterns that match an entry of `Article.references` pass;
  - a pattern with no matching entry is flagged and produces the blocker `unsupported_citation`, with `acceptable: false` (decision N1);
  - when `references = null`, every citation pattern is flagged.

  Refs: FR-026
- [ ] T112 [P] [US1] Unit tests for the statement blocking rule (`data-model.md StatementChecks.numbers`, `StatementChecks.citations`, `StatementChecks.meaning`, `StatementChecks.acceptance`, `Sentence.kind`, `Sentence.origin`; decision N1), in `backend/tests/unit/test_statement_checks.py`:
  - blocked by flagged numbers, flagged citations, a meaning rating other than `supported`, or an unsourced user-written factual sentence;
  - an acceptance unblocks only what it covers: a meaning flag with `acceptable = true`, and an unsourced user-written factual sentence;
  - flagged numbers and flagged citations are never unblocked by an acceptance (decision N1).

  Refs: FR-025, FR-025a, FR-026, FR-029, FR-031, SC-003
- [ ] T112a [P] [US1] Unit tests for the formula rule (`data-model.md ContentBlock.has_formula`, `StatementChecks.meaning`; decision A11), in `backend/tests/unit/test_formula_rule.py`:
  - a statement whose reference points to a block with `has_formula = true` is rated `unclear` with the fixed reason, and the model is not called;
  - it cannot be accepted (`meaning.acceptable = false`) and blocks approval until no referenced block has `has_formula`: it is re-sourced to blocks without a formula, set to `connective`, or removed;
  - a text-only edit that keeps the references keeps the flag;
  - the same applies to analysis items, script sentences and scene narration.

  Refs: FR-025a
- [ ] T113 [P] [US1] Unit tests for durations (`data-model.md Script.estimated_duration_s`, `Project.target_length_s`), in `backend/tests/unit/test_durations.py`:
  - estimates per section and in total, at 150 wpm until calibration ([Resolved issue A5](#resolved-issues));
  - approval is blocked when the estimate exceeds target × 1.10 or 300 s minus overhead, with `over_by_s`;
  - the target must be between 30 and 300 s, default 60.

  Refs: FR-027, FR-030, FR-057
- [ ] T114 [P] [US1] Unit tests for approvals (`data-model.md Approval.content_hash`, `Approval.revoked_reason`, `Approval.accepted_flags`), in `backend/tests/unit/test_approvals.py`:
  - an approval is valid only if it is not revoked and its hash matches;
  - any edit revokes it, and revoking the script approval also revokes the storyboard approval;
  - `require_approved_script()` refuses without a valid approval;
  - `approved_at` and the version are recorded;
  - accepted flags are stored with the approval.

  Refs: FR-003, FR-004, FR-025a, FR-033
- [ ] T115 [P] [US1] Unit tests for script edit operations (`data-model.md Script.status`, `Sentence.origin`, `Sentence.fact_ids`), in `backend/tests/unit/test_script_ops.py`:
  - covers edit, insert and delete sentence, set kind, relink and rename section;
  - each operation creates a new version;
  - user-written text is marked;
  - other sections are unchanged.

  Refs: FR-031, FR-004
- [ ] T116 [P] [US1] Unit tests for the section-regeneration splice, in `backend/tests/unit/test_section_regen.py`: only the target section is replaced, and every other section, including manual edits, stays byte-identical — Refs: FR-032
- [ ] T117 [P] [US1] Unit tests for LLM output validation and retry ([contracts/llm-outputs.md](contracts/llm-outputs.md) §1–4 and §7), in `backend/tests/unit/test_llm_validation.py`:
  - rejects unknown fact IDs and factual sentences without fact IDs;
  - the word budget must be within ±10 %;
  - English only;
  - after 2 retries the step fails with `llm_output_invalid`;
  - a missing verdict becomes `unclear`.

  Refs: Principle III, FR-024, FR-025a, FR-028, NFR-010
- [ ] T118 [P] [US1] Unit tests for project stage transitions, in `backend/tests/unit/test_project_stage.py`: from `input` to `script_approved` in order, and an edit returns the project to `script_draft` — Refs: FR-002
- [ ] T119 [P] [US1] Unit tests for the script export, in `backend/tests/unit/test_script_export.py`:
  - the text document holds the sections, each reference (page and quote) and the attribution;
  - no article text appears beyond the quotes.

  Refs: FR-063, FR-064, FR-065
- [ ] T120 [P] [US1] Integration tests for PDF extraction on the fixture set (`data-model.md Article.metadata`, `Article.references`, `ContentBlock.has_formula`, `Figure.extracted`, `Table.extracted`, `Article.extraction_warnings`), in `backend/tests/integration/test_extract_pdf.py`:
  - metadata: title, authors, date and page count, each with a found/missing flag;
  - headings and their order, and page numbers;
  - repeated headers and footers are removed;
  - the reference section is detected, and blocks with formulas are marked by the research R11 thresholds, including the paragraphs just below and at the threshold (decisions A10, A11);
  - figures and tables are extracted, and failures are listed;
  - scanned PDF → `no_extractable_text`; non-English → `not_english`;
  - the child process has time and memory limits.

  Refs: FR-012, FR-014, FR-015, FR-021, FR-022, FR-025a, FR-026, Principle V
- [ ] T121 [P] [US1] Integration test for the analysis pipeline with the fake LLM (`data-model.md Analysis.facts`, `AnalysisItem.fact_ids`, `Fact.category`), in `backend/tests/integration/test_analysis_pipeline.py`:
  - chunks hold ≤ 4,500 tokens;
  - unverified facts are dropped and logged;
  - fields the article does not support show `NotStated`;
  - every item has at least one reference.

  Refs: FR-023, FR-024
- [ ] T122 [P] [US1] Integration test for script generation and checks with the fake LLM (`data-model.md StatementChecks.meaning`), in `backend/tests/integration/test_script_pipeline.py`:
  - sections are named, and factual sentences are sourced;
  - checks are filled in;
  - the seeded unsupported sentence is flagged with a reason and blocks approval until it is edited, relinked, removed or accepted;
  - a meaning-check error gives `unclear`;
  - retrying re-checks only the unclear statements.

  Refs: FR-025a, FR-028, FR-029
- [ ] T123 [P] [US1] Integration test for job invalidation, in `backend/tests/integration/test_script_invalidation.py`: editing the script while a `meaning_check` job is queued removes that job and tells the user — Refs: FR-005a
- [ ] T123a [P] [US1] Integration test for editing while a dependent job runs (decision A4), in `backend/tests/integration/test_running_job_conflict_script.py`:
  - a script `PATCH` while a dependent heavy job (for example `meaning_check`) is running returns `409 running_job_conflict` naming the job, and the edit is not applied;
  - the same request with `confirm=true` cancels the job and applies the edit;
  - queued dependents are cancelled without confirmation and listed in `cancelled_jobs[]`.

  Refs: FR-003, FR-005a
- [ ] T123b [P] [US1] Integration test for formula-sourced script statements (decision A11), in `backend/tests/integration/test_formula_statement_flow.py`:
  - accepting a script sentence whose reference points to a `has_formula` block returns `409 formula_statement_not_acceptable`; no acceptance is recorded and approval stays blocked;
  - a text-only `edit_sentence` keeps the flag;
  - each of these clears it, because no referenced block has `has_formula` any more: re-sourcing (`relink_sentence`) to a block without a formula, `set_sentence_kind` to `connective`, and `delete_sentence`;
  - after that the script can be approved.

  Refs: FR-025a, FR-029, FR-031
- [ ] T123c [P] [US1] Integration test for number and citation flags in the script (decision N1; `data-model.md StatementChecks.numbers`, `StatementChecks.citations`, `StatementChecks.acceptance`), in `backend/tests/integration/test_number_citation_flags.py`:
  - accepting a sentence with an unmatched number returns `409 number_unmatched_not_acceptable`; accepting one with an unsupported citation returns `409 unsupported_citation_not_acceptable`; no acceptance is recorded and approval stays blocked;
  - a sentence with both an acceptable meaning flag and a number flag: the accept covers the meaning flag only, and the number flag still blocks;
  - each of these clears the number flag: correcting the number to match the passage (`edit_sentence`), re-sourcing to a passage containing it (`relink_sentence`), and `delete_sentence`;
  - each of these clears the citation flag: removing the citation (`edit_sentence`) and `delete_sentence`;
  - after that the script can be approved.

  Refs: FR-025, FR-026, FR-033, SC-003
- [ ] T124 [P] [US1] Integration test for the project lifecycle (`data-model.md Project.deleted_at`), in `backend/tests/integration/test_projects.py`:
  - create, list, and open in ≤ 1 s;
  - delete cancels the project's jobs and garbage-collects unreferenced blobs;
  - data persists across a restart.

  Refs: FR-001, FR-060, NFR-005
- [ ] T125 [P] [US1] `LanguageModelPort` contract suite in `backend/tests/contract/test_llm_port.py`: the fake runs always; the real Ollama adapter runs under `gpu` — Refs: Principle IV
- [ ] T126 [P] [US1] Contract tests for the artifact and approval repositories, in `backend/tests/contract/test_artifact_repos.py`: versioned `get_current`, `get_version` and `save_new_version`; saved versions never change — Refs: FR-060, FR-033
- [ ] T127 [P] [US1] API contract tests, in `backend/tests/contract/test_api_us1.py`:
  - endpoints: projects, article, references, analysis, script;
  - ETag/If-Match, with `409 version_conflict` on a stale version;
  - `approval_blocked` with `blockers[]` (including the `unsupported_citation` kind; decision A10), `duration_exceeded` with `over_by_s`, and `approval_required`;
  - script `PATCH`: `409 running_job_conflict` with `job {id, kind, project_id}`, the `confirm=true` repeat, and `cancelled_jobs[]` (decision A4);
  - accepting a formula-sourced statement returns `409 formula_statement_not_acceptable` (decision A11); accepting a statement whose only flags are number or citation flags returns `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable` (decision N1);
  - every blocker carries `acceptable`, set per kind as in the `Blocker` schema.

  Refs: FR-003, FR-005a, FR-025, FR-025a, FR-026, FR-030, FR-062
- [ ] T128 [P] [US1] Vitest test for the article view, in `frontend/tests/article.test.tsx`:
  - metadata with found/missing flags and the page count;
  - the standard sections found and missing;
  - the extraction status of figures and tables.

  Refs: FR-014, FR-015, FR-021
- [ ] T129 [P] [US1] Vitest test for the script editor, in `frontend/tests/script.test.tsx`:
  - estimated length per section and in total;
  - user-written marker and unsourced label;
  - regenerate-section dialog with an optional instruction;
  - flags with reasons; an accept option only for meaning flags and unsourced user-written claims;
  - number and unsupported-citation flags have no accept option and explain the fix: correct the number, re-source or remove the statement; remove the citation or the statement (decision N1);
  - a formula-source flag has no accept option and explains that the statement must be re-sourced to a block without a formula, set to connective, or removed (decision A11);
  - the "over by N s" message when approval is blocked;
  - an edit after approval shows the script as not approved again;
  - a `409 running_job_conflict` opens the confirm-cancel dialog naming the job; confirming repeats the edit with `confirm=true`.

  Refs: FR-030, FR-031, FR-032, FR-025a, FR-026, FR-004, FR-005a
- [ ] T130 [P] [US1] Vitest test for the traceability panel, in `frontend/tests/traceability.test.tsx`: the quoted passage is shown with its PDF page — Refs: FR-062
- [ ] T131 [P] [US1] Playwright test with the fake LLM, in `frontend/e2e/us1-script.spec.ts`: upload the fixture PDF → metadata → analysis → script → open a reference → edit → regenerate a section → approve → export — Refs: FR-002, FR-003, FR-033, FR-063

### Implementation for User Story 1

- [ ] T132 [US1] Record pypdf, pdfplumber, pdfminer.six, pypdfium2, lingua-language-detector, pysbd, python-multipart and reportlab (dev-only) in `THIRD_PARTY_LICENSES.md`, then add them to `backend/pyproject.toml` — Refs: Principle II, FR-044
- [ ] T133 [P] [US1] `Article`, `Section`, `ContentBlock`, the `SourceLocation` union, `Figure`, `Table`, `ArticleMetadata` and `ReferenceList` (`data-model.md Article.metadata`, `Article.language`, `Article.article_text`, `Article.sections`, `Article.blocks`, `Article.standard_sections`, `Article.references`, `Article.meaningful_check`, `Article.extraction_warnings`, `ContentBlock.kind`, `ContentBlock.has_formula`, `Section.heading`, `SourceLocation`, `Figure.image_blob_hash`, `Table.cells`) in `backend/src/rwb/domain/article.py` — Refs: FR-018, FR-019, FR-025a, FR-026
- [ ] T134 [P] [US1] `Source` (`data-model.md Source.version`, `Source.origin`, `Source.format`, `Source.original_blob_hash`, `Source.robots_outcome`, `Source.content_hash`) in `backend/src/rwb/domain/source.py` — Refs: FR-018, FR-020
- [ ] T135 [P] [US1] Rules for meaningful articles, standard sections and the reference section (decision A10) in `backend/src/rwb/domain/article_checks.py` — Refs: FR-015, FR-017, FR-026
- [ ] T136 [P] [US1] Quote matcher in `backend/src/rwb/domain/quote_match.py` — Refs: FR-024
- [ ] T137 [P] [US1] Number check in `backend/src/rwb/domain/number_check.py` — Refs: FR-025
- [ ] T138 [P] [US1] Citation check against `Article.references`, producing `unsupported_citation` (decision A10), in `backend/src/rwb/domain/citation_check.py` — Refs: FR-026
- [ ] T139 [P] [US1] Domain types for references and checks:
  - `Fact` and `SourceReference` (`data-model.md Fact.id`, `Fact.category`, `Fact.statement`, `Fact.reference`, `SourceReference.block_id`, `SourceReference.quote`, `SourceReference.char_start`, `SourceReference.char_end`, `SourceReference.location`, `SourceReference.verified`) in `backend/src/rwb/domain/facts.py`;
  - `StatementChecks` (`data-model.md StatementChecks.numbers`, `StatementChecks.citations`, `StatementChecks.meaning`, `StatementChecks.acceptance`), the blocking rule (number and citation flags are never acceptable; decision N1) and the formula rule, which sets `meaning.acceptable = false` so the flag cannot be accepted (decision A11) in `backend/src/rwb/domain/statement_checks.py`.

  Refs: FR-024, FR-025, FR-025a, FR-026
- [ ] T140 [P] [US1] `Analysis`, `AnalysisItem` and `NotStated` (`data-model.md Analysis.facts`, `Analysis.problem`, `Analysis.method`, `Analysis.contributions`, `Analysis.key_findings`, `Analysis.limitations`, `Analysis.model_fingerprint`, `AnalysisItem.fact_ids`) in `backend/src/rwb/domain/analysis.py` — Refs: FR-023
- [ ] T141 [US1] `Script`, `ScriptSection` and `Sentence`, with the edit operations and the section splice (`data-model.md Script.version`, `Script.parent_version`, `Script.target_length_s`, `Script.sections`, `Script.content_hash`, `Script.status`, `ScriptSection.id`, `Sentence.kind`, `Sentence.fact_ids`, `Sentence.origin`), in `backend/src/rwb/domain/script.py` — Refs: FR-028, FR-029, FR-031, FR-032
- [ ] T142 [P] [US1] Durations (`data-model.md Script.estimated_duration_s`) in `backend/src/rwb/domain/durations.py`:
  - words-per-minute estimates;
  - overhead = attribution card + pauses (Interpretation 5);
  - the approval duration rule and `over_by_s`.

  Refs: FR-027, FR-030, FR-057
- [ ] T143 [US1] Approvals in `backend/src/rwb/domain/approvals.py`: the `Approval` record, the validity rule, the gate functions `require_approved_script()` / `require_approved_storyboard()`, and the revocation cascade (`data-model.md Approval.artifact_kind`, `Approval.artifact_id`, `Approval.artifact_version`, `Approval.content_hash`, `Approval.approved_at`, `Approval.accepted_flags`, `Approval.revoked_at`, `Approval.revoked_reason`) — Refs: FR-003, FR-004, FR-033
- [ ] T144 [US1] Extend `backend/src/rwb/domain/project.py` with the stage transitions up to `script_approved` and the return to draft on edit — Refs: FR-002, FR-004
- [ ] T145 [P] [US1] Script export (text, references with page and quote, attribution) in `backend/src/rwb/domain/script_export.py` — Refs: FR-063, FR-064, FR-065
- [ ] T146 [P] [US1] `LanguageModelPort` with `LlmRequest`, `LlmResult` and the errors (`LlmUnavailable`, `LlmOutputInvalid`, `LlmCancelled`, `LlmOutOfMemory`) in `backend/src/rwb/ports/llm.py` — Refs: Principle IV
- [ ] T147 [P] [US1] Ports in two files:
  - `ExtractorPort.extract_pdf` in `backend/src/rwb/ports/extractor.py`;
  - extend `backend/src/rwb/ports/storage.py` with `ArtifactRepository` and `ApprovalRepository`.

  Refs: Principle IV
- [ ] T148 [P] [US1] Language detection (lingua, main text only) and sentence segmentation (pysbd) helpers in `backend/src/rwb/adapters/extract_common/text.py` (accepted layout choice, see [Resolved issues](#accepted-layout-and-format-choices-former-section-b)) — Refs: FR-022, NFR-010
- [ ] T149 [P] [US1] Upload validator (magic bytes, pypdf encryption and page count, size) in `backend/src/rwb/adapters/extract_pdf/validate.py` — Refs: FR-006, Principle VI
- [ ] T150 [US1] PDF layout extraction in `backend/src/rwb/adapters/extract_pdf/layout.py`:
  - pdfplumber/pdfminer.six blocks with font statistics;
  - removal of repeated headers and footers;
  - page numbers;
  - the canonical `article_text` with offsets;
  - `has_formula` on blocks with a run in a math font, or with mathematical characters at or above the research R11 threshold (`data-model.md ContentBlock.has_formula`; decision A11). The thresholds are starting values: if T120 shows misclassified fixtures, recalibrate them and record the new values in research R11.

  Refs: FR-012, FR-019, FR-025a
- [ ] T151 [US1] Heading detection (font statistics, numbering), section building, and the reference list (`data-model.md Article.references`; decision A10) in `backend/src/rwb/adapters/extract_pdf/headings.py` — Refs: FR-012, FR-015, FR-026
- [ ] T152 [P] [US1] Figure and table extraction (`data-model.md Figure.extracted`, `Table.extracted`, `Article.extraction_warnings`) in `backend/src/rwb/adapters/extract_pdf/figures.py`: pypdfium2 crops, captions found by proximity, failures recorded — Refs: FR-021
- [ ] T153 [US1] `ExtractorPort` adapter in `backend/src/rwb/adapters/extract_pdf/extractor.py`: runs extraction in a child process with time and memory limits; scanned PDFs → `no_extractable_text`; language gate — Refs: FR-012, FR-022, Principle VI
- [ ] T154 [US1] Ollama structured-generation adapter in `backend/src/rwb/adapters/llm_ollama/adapter.py`:
  - `format` schema, `think: false`;
  - temperature, seed, `num_ctx` 8192 and keep-alive from the benchmark configuration;
  - cancels by closing the stream;
  - maps out-of-memory errors to `LlmOutOfMemory`;
  - provides the fingerprint.

  Refs: Principle III, FR-005a
- [ ] T155 [P] [US1] Fake LLM adapter that replays recorded JSON in `backend/src/rwb/adapters/fakes/llm.py` — Refs: Principle V
- [ ] T156 [US1] Migration `0002` (sources, articles, analyses, scripts, approvals) in `backend/src/rwb/adapters/storage_sqlite/migrations/` — Refs: FR-060
- [ ] T157 [US1] SQLite artifact and approval repositories in `backend/src/rwb/adapters/storage_sqlite/artifact_repos.py` — Refs: FR-060, FR-033
- [ ] T158 [P] [US1] Versioned prompts in `backend/src/rwb/application/prompts/`: `extract_facts.v1.md`, `analyze.v1.md`, `write_script.v1.md`, `rewrite_section.v1.md`, `check_support.v1.md`. Article text and user instructions go in fenced data blocks. The prompts ask for plain English for non-specialist adults and spoken-form formulas ([Resolved issue A11](#resolved-issues)) — Refs: Principle III, FR-028, NFR-010
- [ ] T159 [US1] Structured-call helper in `backend/src/rwb/application/llm_calls.py`:
  - validates in the application layer;
  - retries up to 2 times with the errors appended;
  - caches by prompt version and model digest.

  Refs: Principle III
- [ ] T160 [US1] Use case to create a project from an upload and enqueue the `extract` job, in `backend/src/rwb/application/ingest_pdf.py` — Refs: FR-001, FR-006, FR-018
- [ ] T161 [US1] Project use cases in `backend/src/rwb/application/projects.py`: list, open, delete (cancel the project's jobs, garbage-collect blobs), set target length — Refs: FR-001, FR-027, FR-060
- [ ] T162 [US1] Analysis use case in `backend/src/rwb/application/analysis.py`:
  - map: facts per chunk;
  - verify each quote, and drop and log unverified facts;
  - reduce into the analysis.

  Refs: FR-023, FR-024
- [ ] T163 [US1] Script generation and section regeneration in `backend/src/rwb/application/script_generation.py`; the word budget comes from the target length and words-per-minute, minus overhead — Refs: FR-028, FR-029, FR-032
- [ ] T164 [US1] Statement checking in `backend/src/rwb/application/statement_checking.py`:
  - number checks, and citation checks against `Article.references` (decision A10);
  - statements citing a `has_formula` block are rated `unclear` without calling the model, with `meaning.acceptable = false` (decision A11);
  - meaning check for the rest in batches of ≤ 5 at temperature 0;
  - errors give `unclear`;
  - results cached per statement, quotes, model and prompt.

  Refs: FR-025, FR-025a, FR-026
- [ ] T165 [US1] Script review in `backend/src/rwb/application/script_review.py`:
  - edit operations, which revoke approval and invalidate dependent jobs;
  - accept a flag, covering only acceptable flags; a statement with none is refused with `formula_statement_not_acceptable` (decision A11), `number_unmatched_not_acceptable` or `unsupported_citation_not_acceptable` (decision N1);
  - approve, recording the time, version and accepted flags.

  Refs: FR-004, FR-005a, FR-031, FR-033, FR-025, FR-025a, FR-026
- [ ] T165a [US1] Running-job conflict on edit (decision A4) in `backend/src/rwb/application/jobs.py`, used by `backend/src/rwb/application/script_review.py`:
  - queued dependents are cancelled and returned;
  - a running dependent raises a conflict naming the job, unless `confirm=true`, in which case it is cancelled before the edit is saved.

  Refs: FR-003, FR-005a
- [ ] T166 [P] [US1] Reference lookup and script export in `backend/src/rwb/application/traceability.py` — Refs: FR-062, FR-063
- [ ] T167 [US1] Worker handlers in `backend/src/rwb/worker/handlers_us1.py`: `extract` (light); `analyze`, `generate_script`, `regenerate_section` and `meaning_check` (heavy) — Refs: FR-005a, FR-060
- [ ] T168 [US1] Projects router in `backend/src/rwb/api/routers/projects.py`:
  - multipart upload with a streaming 50 MB cap;
  - list;
  - get with step status;
  - delete;
  - target length.

  Refs: FR-001, FR-005, FR-006, FR-027
- [ ] T169 [P] [US1] Article router in `backend/src/rwb/api/routers/article.py`:
  - article view;
  - references;
  - reference-only figure image, re-encoded as PNG.

  Refs: FR-014, FR-015, FR-021, FR-021a, FR-062
- [ ] T170 [P] [US1] Analysis and script router in `backend/src/rwb/api/routers/script.py`:
  - ETag/If-Match;
  - `PATCH` with `?confirm=true`, `409 running_job_conflict` naming the job, and `cancelled_jobs[]` (decision A4);
  - blockers;
  - accept a flag (with `409 formula_statement_not_acceptable`, `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable` when the statement has no acceptable flag) and retry checks;
  - approve and export.

  Refs: FR-030, FR-033, FR-063, FR-025, FR-025a, FR-026, FR-005a
- [ ] T171 [P] [US1] Project screens:
  - project list in `frontend/src/app/page.tsx`;
  - new project (PDF upload, specific error messages) in `frontend/src/app/projects/new/page.tsx`;
  - delete action.

  Refs: FR-001, FR-006, FR-011
- [ ] T172 [P] [US1] Article view in `frontend/src/app/project/article/page.tsx` (query-param route, see [Resolved issues](#accepted-layout-and-format-choices-former-section-b)) — Refs: FR-014, FR-015, FR-021
- [ ] T173 [P] [US1] Analysis view in `frontend/src/app/project/analysis/page.tsx`, with "not stated in the article" markers — Refs: FR-023
- [ ] T173a [P] [US1] `ConfirmCancelDialog` in `frontend/src/components/ConfirmCancelDialog.tsx`: names the running job from a `409 running_job_conflict` and, on confirmation, repeats the request with `confirm=true` (decision A4) — Refs: FR-005a, FR-005
- [ ] T174 [US1] Script editor in `frontend/src/app/project/script/page.tsx` and `frontend/src/components/ScriptSection.tsx`:
  - target length picker (30–300 s);
  - estimates per section and in total;
  - edit, regenerate, approve and export;
  - on `409 running_job_conflict`, uses `ConfirmCancelDialog` (T173a).

  Refs: FR-027, FR-030, FR-031, FR-032, FR-033, FR-063, FR-005a
- [ ] T175 [P] [US1] Traceability and flag components in `frontend/src/components/SourceReference.tsx` and `frontend/src/components/StatementFlags.tsx`. `StatementFlags` shows the accept option only for blockers with `acceptable: true` (`meaning_not_supported`, `meaning_unclear` without a formula, `unsourced`); for every other kind (formula-sourced statements, `number_unmatched`, `unsupported_citation` and the non-statement kinds) it hides the option and shows how to fix the flag (decisions A11, N1) — Refs: FR-062, FR-025, FR-025a, FR-026
- [ ] T176 [P] [US1] Step status bar (not started, queued with position, running with progress, completed, failed, needs re-approval) in `frontend/src/components/StepStatusBar.tsx` — Refs: FR-005, FR-002

### Checkpoint for User Story 1

- [ ] T177 [P] [US1] `gpu` evaluation on the PDF half of the test set (T103a), in `backend/tests/eval/test_sc003_sc004a_pdf.py`: 100 % of references point to an existing quote at the stated location; 0 unmatched numbers; every approved statement is either rated supported or has a recorded acceptance ([Resolved issue A7](#resolved-issues)) — Refs: SC-003, SC-004a
- [ ] T178 [P] [US1] `gpu` evaluation in `backend/tests/eval/test_sc004a_seeded.py`, with fixtures in `backend/tests/fixtures/eval/seeded_unsupported.json`: on ≥ 20 seeded unsupported statements, ≥ 80 % are rated `not_supported` or `unclear` — Refs: SC-004a
- [ ] T179 [P] [US1] `eval` evaluation on 20 born-digital PDFs (slow, no GPU; decision A13 and its 2026-12-15 follow-up), run at checkpoints and not in the default suite, in `backend/tests/eval/test_sc006_pdf_extraction.py`. It uses the 20 PDFs and the correct answers from T102a. Title and abstract must be correct for ≥ 90 %, and section presence or absence for ≥ 80 % — Refs: SC-006
- [ ] T180 [P] [US1] `gpu` benchmark `sc018_script` in `backend/tests/eval/test_sc018_script.py`: benchmark PDF from upload to a script ready for review in ≤ 10 min, with the timings recorded — Refs: SC-018
- [ ] T181 [US1] Write the SC-004 reviewer protocol and results sheet in `backend/tests/eval/sc004_review.md`, and run it on the PDF half (T103a) with a subject-matter reviewer. If no reviewer is available yet ([Open issue A16](#open-issues)), the protocol is still written and the checkpoint report lists SC-004 as pending — Refs: SC-004
- [ ] T182 [US1] Run the checkpoint and report the results; stop for owner approval before any merge:
  - `scripts/check.sh --eval` (which runs T179) and `npm --prefix frontend run e2e`;
  - quickstart "User Story 1";
  - Foundational check 4 again, now including upload under a simulated low-hardware probe;
  - T177–T181 (SC-004 may be reported as pending; see T181).

  Refs: FR-001, FR-002, FR-003, FR-004, FR-006, FR-033, NFR-011, SC-006, SC-018

---

## Phase 3: User Story 2 — Approved storyboard (P2) — branch `001-phase-3-us2-storyboard`

**Goal**: Turn the approved script into a storyboard and give each scene a still preview. Edit,
reorder, add and remove scenes, regenerate one scene, and approve.

**Independent test**: User Story 2 "Independent Test" and quickstart "User Story 2", starting from
an approved fixture script.

- [ ] T183 [US2] Create branch `001-phase-3-us2-storyboard` from an up-to-date `main` (after the Phase 2 merge); no files change — Refs: Development Workflow

### Tests for User Story 2 (write first, confirm they fail)

- [ ] T184 [P] [US2] **Security boundary**: unit tests for the SVG sanitizer, in `backend/tests/unit/test_svg_sanitize.py`, with a malicious corpus in `backend/tests/fixtures/svg/`. Must fail before T206 is started.
  - Removes `<script>`, `on*` handlers, `foreignObject`, `use`/`href`/`xlink:href`, `image`, `style`, `text` and external `url()` references.
  - Rejects entity expansion and XXE.
  - Preserves allowlisted elements and attributes, and the output parses again.

  Refs: FR-043, NFR-007, Principle VI
- [ ] T185 [P] [US2] Unit tests for visual-spec validation ([contracts/visual-spec.md](contracts/visual-spec.md); `data-model.md Scene.visual_elements`), in `backend/tests/unit/test_visual_spec.py`:
  - element counts per kind; labels ≤ 32 characters;
  - any label containing a number needs a `fact_id`;
  - chart values pass the number check;
  - illustration icon IDs exist in the library;
  - ≤ 4 elements per scene; English text.

  Refs: FR-021a, FR-025, FR-036, FR-037, FR-038, FR-042, NFR-010
- [ ] T186 [P] [US2] Hypothesis tests for the partition rule, in `backend/tests/unit/test_partition.py`:
  - every approved sentence id appears exactly once, in order (`data-model.md SceneSentence.script_sentence_id`); the rule compares ids, not text;
  - an item edited in the storyboard keeps its `script_sentence_id` and still satisfies the rule;
  - user-added narration is allowed;
  - gaps and duplicates are rejected.

  Refs: FR-035
- [ ] T187 [P] [US2] Unit tests for storyboard edit operations (`data-model.md Scene.drawing_order`, `Scene.animation`, `Scene.transition_out`, `Scene.revision`, `Storyboard.estimated_duration_s`, `SceneSentence.kind`, `SceneSentence.fact_ids`, `SceneSentence.origin`), in `backend/tests/unit/test_storyboard_ops.py`:
  - edit narration (same sourcing and labelling rules as script edits): an edited item keeps its `script_sentence_id` and gets `origin = user_written`; a `factual` item needs `fact_ids`;
  - `set_narration_kind` and `relink_narration` behave like the script's `set_sentence_kind` and `relink_sentence`, and re-run the item's checks;
  - items taken from the script copy `kind` and `fact_ids` from their script sentence;
  - edit element; set drawing order (must be a permutation); set animation; set transition;
  - add, remove and reorder scenes;
  - each operation creates a new version, increments `revision`, recomputes the total estimate and revokes approval.

  Refs: FR-034, FR-040, FR-029, FR-031, FR-004, FR-048
- [ ] T188 [P] [US2] Unit tests for storyboard approval blockers (`data-model.md Storyboard.status`, `Storyboard.script_id`), in `backend/tests/unit/test_storyboard_approval.py`:
  - blocked when: there are no scenes, a scene has no narration or no visual, a value is unsourced, a flag is not accepted, a `narration_mismatch` or `unassigned_sentence` blocker remains, or the total exceeds 300 s minus overhead;
  - `require_approved_storyboard()` refuses without a valid approval;
  - a script edit revokes the storyboard approval (`script_changed`); relinking is tested in T188a.

  Refs: FR-041, FR-003, FR-004
- [ ] T188a [P] [US2] Unit tests for `relink_script` (`data-model.md Storyboard.script_id`; decision A3), in `backend/tests/unit/test_storyboard_relink.py`:
  - it creates a new storyboard version that points to the newly approved script version, keeping every scene and manual edit;
  - an item whose script sentence was removed from the script, or whose script sentence's text changed between the two script versions, gets `narration_mismatch`; an item the user edited in the storyboard, with an unchanged script sentence, does not;
  - a new-version sentence in no scene gets `unassigned_sentence`, naming its neighbouring scenes;
  - approval stays blocked until narration edits clear every flag;
  - it is refused with `approval_required` without a valid approval of the target script version;
  - it counts as an edit.

  Refs: FR-035, FR-041, FR-004, FR-003
- [ ] T189 [P] [US2] Unit tests for the scene-regeneration splice, in `backend/tests/unit/test_scene_regen.py`:
  - target `visuals`, `narration` or `both`;
  - only the target scene changes, and every other scene, including manual edits, stays byte-identical;
  - regenerated narration gets the number, quote and meaning checks;
  - regenerating counts as an edit.

  Refs: FR-040a, FR-004, FR-024, FR-025, FR-025a
- [ ] T190 [P] [US2] Unit tests for validating the storyboard model outputs ([contracts/llm-outputs.md](contracts/llm-outputs.md) §5–6), in `backend/tests/unit/test_storyboard_llm_validation.py` — Refs: Principle III, FR-034, FR-035
- [ ] T191 [P] [US2] Unit tests for layout, in `backend/tests/unit/test_layout.py`:
  - 80 px safe margins;
  - the bottom 200 px band stays free for subtitles;
  - text ≥ 36 px at 1080p;
  - every kind lays out inside the canvas;
  - layout is deterministic.

  Refs: FR-036, FR-037
- [ ] T192 [P] [US2] Integration test for the illustration library, in `backend/tests/integration/test_illustration_library.py`:
  - every icon passes the sanitizer and is stroke-only;
  - every index entry has keywords, and IDs are unique;
  - a license file is present.

  Refs: FR-042, FR-043, FR-044
- [ ] T193 [P] [US2] Golden-image tests for still rendering, in `backend/tests/integration/test_render_still.py`, with images in `backend/tests/fixtures/golden/stills/`: one per element kind plus a full scene, compared within a tolerance — Refs: FR-039, Principle V
- [ ] T194 [P] [US2] Integration test that stills contain no original figure (`data-model.md Figure.image_blob_hash`), in `backend/tests/integration/test_still_no_figures.py`:
  - scene drawing and still inputs never carry a figure blob;
  - the rendered still differs from every fixture figure crop.

  Refs: FR-021a, FR-065
- [ ] T195 [P] [US2] `RenderEnginePort` contract for `plan_scene` and `render_still`, run against the fake and Skia engines, in `backend/tests/contract/test_render_port_still.py` — Refs: Principle IV
- [ ] T196 [P] [US2] Integration test for the storyboard pipeline with the fake LLM, in `backend/tests/integration/test_storyboard_pipeline.py`:
  - generation without a valid script approval → `approval_required`;
  - every scene has narration, elements, drawing order, animation, transition and an estimate;
  - the still job (light lane) is not blocked by a heavy job;
  - regenerate one scene, accept a flag, approve.

  Refs: FR-003, FR-034, FR-039, FR-040a, FR-041, FR-005a
- [ ] T196a [P] [US2] Integration test for "keep and adjust" (decision A3), in `backend/tests/integration/test_storyboard_relink_flow.py`:
  - editing the approved script after a storyboard exists revokes both approvals;
  - re-approve the script, then relink: mismatched scenes are flagged;
  - fix their narration and approve the storyboard;
  - the regenerate path still works as the alternative.

  Refs: FR-004, FR-035, FR-041
- [ ] T196b [P] [US2] Integration test for a storyboard `PATCH` while a dependent `regenerate_scene` job runs (decision A4), in `backend/tests/integration/test_running_job_conflict_storyboard.py`:
  - it returns `409 running_job_conflict` naming the job, and the edit is not applied;
  - `confirm=true` cancels the job and applies the edit.

  Refs: FR-003, FR-005a
- [ ] T196c [P] [US2] Integration test for formula-sourced scene narration (decision A11; `data-model.md SceneSentence.fact_ids`, `SceneSentence.kind`), in `backend/tests/integration/test_formula_narration_flow.py`:
  - accepting it returns `409 formula_statement_not_acceptable`, and storyboard approval stays blocked;
  - a text-only `edit_scene_narration` keeps the flag;
  - each of these clears it, because no referenced block has `has_formula` any more: `relink_narration` to a block without a formula, `set_narration_kind` to `connective`, and removing the item.

  Refs: FR-025a, FR-040, FR-041
- [ ] T196d [P] [US2] Integration test for number and citation flags in the storyboard (decision N1; `data-model.md SceneSentence.fact_ids`, `StatementChecks.numbers`, `StatementChecks.citations`, `Scene.visual_elements`), in `backend/tests/integration/test_storyboard_number_citation_flags.py`:
  - narration: accepting an item with an unmatched number returns `409 number_unmatched_not_acceptable`, and one with an unsupported citation returns `409 unsupported_citation_not_acceptable`; storyboard approval stays blocked;
  - narration: correcting the number, `relink_narration` to a passage containing it, or removing the item clears the number flag; removing the citation or the item clears the citation flag;
  - diagram values: a chart or diagram value not in its fact's passage gives a `number_unmatched` blocker with `acceptable: false` and no accept action; correcting the value, changing the element's fact reference to a passage containing it (`edit_element`), or removing the element clears it;
  - after that the storyboard can be approved.

  Refs: FR-025, FR-026, FR-038, FR-040, FR-041, SC-003
- [ ] T197 [P] [US2] API contract tests for the storyboard endpoints, in `backend/tests/contract/test_api_us2.py`:
  - ETag/If-Match;
  - blockers, including `narration_mismatch` and `unassigned_sentence`;
  - the `relink_script`, `set_narration_kind` and `relink_narration` operations;
  - `409 running_job_conflict` and `confirm=true`;
  - `still.png`;
  - accepting formula-sourced scene narration returns `409 formula_statement_not_acceptable` (decision A11); accepting narration whose only flags are number or citation flags returns `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable` (decision N1);
  - every blocker carries `acceptable`, set per kind as in the `Blocker` schema.

  Refs: FR-025, FR-025a, FR-026, FR-039, FR-040, FR-041, FR-005a
- [ ] T198 [P] [US2] Vitest test for the storyboard editor, in `frontend/tests/storyboard.test.tsx`:
  - each scene shows narration, elements, drawing order, animation, transition and duration;
  - reorder, add, remove;
  - the total updates immediately;
  - blockers are shown; an accept option appears only for blockers with `acceptable: true`; formula-source, number and citation flags on narration, and number flags on diagram values, have none and explain the fix (decisions A11, N1);
  - regenerate dialog (target plus instruction);
  - still preview.

  Refs: FR-025a, FR-034, FR-039, FR-040, FR-040a, FR-041
- [ ] T198a [P] [US2] Vitest test, in `frontend/tests/storyboard-relink.test.tsx`:
  - when the storyboard's script is no longer the approved version, the dialog offers **Regenerate storyboard** or **Keep and adjust**;
  - after relinking, the mismatched scenes are flagged;
  - a `409 running_job_conflict` on a storyboard edit opens `ConfirmCancelDialog`.

  Refs: FR-004, FR-041, FR-005a
- [ ] T199 [P] [US2] Playwright test, in `frontend/e2e/us2-storyboard.spec.ts`:
  - with the script not yet approved, storyboard generation is refused (`approval_required`);
  - after approval, generate the storyboard;
  - reorder two scenes, delete one, add one, edit a diagram label;
  - preview a scene and approve.

  Refs: FR-003, FR-040, FR-041

### Implementation for User Story 2

- [ ] T200 [US2] Record skia-python (confirm the wrapper license), svgelements, defusedxml, Pillow, Tabler Icons (MIT) and Kalam (OFL-1.1) in `THIRD_PARTY_LICENSES.md`, then add the libraries to `backend/pyproject.toml` — Refs: Principle II, FR-044
- [ ] T201 [P] [US2] `VisualElementSpec` tagged union and its validation in `backend/src/rwb/domain/visual_spec.py` — Refs: FR-036, FR-037, FR-038, FR-021a, FR-042
- [ ] T202 [P] [US2] `SceneDrawing`, `Stroke`, `TextRun`, `Hatch` and `CanvasSpec` in `backend/src/rwb/domain/drawing.py` — Refs: FR-037, FR-045
- [ ] T203 [US2] `Storyboard`, `Scene` and `AnimationInstruction` in `backend/src/rwb/domain/storyboard.py`, with the edit operations, the `relink_script` operation and its `narration_mismatch` / `unassigned_sentence` blockers (decision A3), the partition rule and the approval rules (`data-model.md Storyboard.script_id`, `Storyboard.scenes`, `Storyboard.estimated_duration_s`, `Storyboard.content_hash`, `Storyboard.status`, `Scene.order`, `Scene.narration`, `Scene.visual_elements`, `Scene.drawing_order`, `Scene.animation`, `Scene.transition_out`, `Scene.estimated_duration_s`, `Scene.revision`, `SceneSentence.id`, `SceneSentence.script_sentence_id`, `SceneSentence.text`, `SceneSentence.kind`, `SceneSentence.fact_ids`, `SceneSentence.origin`, `SceneSentence.checks`). It includes the `set_narration_kind` and `relink_narration` operations; items taken from the script copy `kind` and `fact_ids`; an edited item keeps its `script_sentence_id` and gets `origin = user_written`; the partition rule compares ids — Refs: FR-004, FR-029, FR-031, FR-034, FR-035, FR-040, FR-040a, FR-041, FR-048
- [ ] T204 [US2] Extend `backend/src/rwb/domain/approvals.py` and `backend/src/rwb/domain/project.py`: storyboard approval, the `script_changed` cascade, and stages up to `storyboard_approved` — Refs: FR-002, FR-004
- [ ] T205 [P] [US2] `RenderEnginePort` (`plan_scene`, `render_still`, `engine_fingerprint`) in `backend/src/rwb/ports/render.py` — Refs: Principle IV
- [ ] T206 [P] [US2] Allowlist SVG sanitizer using defusedxml in `backend/src/rwb/adapters/render_skia/svg_sanitize.py` — Refs: FR-043, Principle VI
- [ ] T207 [P] [US2] Curated Tabler Icons subset (about 300 icons) with a keyword index and the MIT license, in `assets/illustrations/tabler/` (`icons/*.svg`, `index.json`, `LICENSE`) — Refs: FR-042, FR-044
- [ ] T208 [P] [US2] Kalam font files and the OFL text in `assets/fonts/kalam/` — Refs: FR-044
- [ ] T209 [US2] SVG to Skia paths (svgelements) with a seeded wobble, in `backend/src/rwb/adapters/render_skia/paths.py` — Refs: FR-037, FR-045
- [ ] T210 [US2] Diagram layouts (`flow`, `cycle`, `hierarchy`, `comparison`) in `backend/src/rwb/adapters/render_skia/layout_diagrams.py` — Refs: FR-036, FR-037
- [ ] T211 [P] [US2] Chart layouts (`bar_chart`, `line_chart`, `key_number`, with hatched fills) in `backend/src/rwb/adapters/render_skia/layout_charts.py` — Refs: FR-037, FR-038
- [ ] T212 [P] [US2] Illustration layout (a sanitized library icon, or programmatic shapes with labels) in `backend/src/rwb/adapters/render_skia/layout_illustration.py` — Refs: FR-042
- [ ] T213 [US2] `plan_scene` and `render_still` (final drawn state, no hand, PNG) in `backend/src/rwb/adapters/render_skia/engine.py` — Refs: FR-039
- [ ] T214 [P] [US2] Fake render engine in `backend/src/rwb/adapters/fakes/render.py` — Refs: Principle V
- [ ] T215 [US2] Migration `0003` (storyboards) in `backend/src/rwb/adapters/storage_sqlite/migrations/` — Refs: FR-060
- [ ] T216 [P] [US2] Prompts `plan_storyboard.v1.md` and `rewrite_scene.v1.md` in `backend/src/rwb/application/prompts/`. Inputs: library index, visual-spec catalogue, figure captions and table values as text, scene-count guidance — Refs: FR-034, FR-040a, FR-021a
- [ ] T217 [US2] Storyboard generation in `backend/src/rwb/application/storyboard_generation.py`: calls the `require_approved_script()` gate first, then validates the partition and the elements — Refs: FR-003, FR-034, FR-035, FR-038
- [ ] T218 [US2] Storyboard review in `backend/src/rwb/application/storyboard_review.py`:
  - edit operations, including `relink_script` (requires a valid approval of the target script version; decision A3);
  - scene regeneration, with checks on the narration;
  - accept a flag, covering only acceptable flags; narration with none is refused with `formula_statement_not_acceptable` (decision A11), `number_unmatched_not_acceptable` or `unsupported_citation_not_acceptable` (decision N1); approve;
  - invalidation of dependent jobs through the running-job conflict of T165a (decision A4).

  Refs: FR-003, FR-040, FR-040a, FR-041, FR-005a, FR-025, FR-025a, FR-026
- [ ] T219 [US2] Scene still use case in `backend/src/rwb/application/scene_still.py`: a light job, cached by the visual-plan key — Refs: FR-039, FR-058
- [ ] T220 [US2] Worker handlers in `backend/src/rwb/worker/handlers_us2.py`: `generate_storyboard` and `regenerate_scene` (heavy), `scene_still` (light) — Refs: FR-005a
- [ ] T221 [US2] Storyboard router in `backend/src/rwb/api/routers/storyboard.py`:
  - generate, get;
  - `PATCH` with `relink_script`, `set_narration_kind`, `relink_narration` (`data-model.md SceneSentence.kind`, `SceneSentence.fact_ids`), `?confirm=true` and `409 running_job_conflict`;
  - regenerate scene, `still.png`;
  - accept a flag (with `409 formula_statement_not_acceptable`, `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable` when the narration has no acceptable flag), approve.

  Refs: FR-025, FR-026, FR-039, FR-040, FR-040a, FR-041, FR-005a
- [ ] T222 [US2] Storyboard screen in `frontend/src/app/project/storyboard/page.tsx`: scene list, live total, blockers, approve; on `409 running_job_conflict`, uses `ConfirmCancelDialog` (T173a) — Refs: FR-034, FR-040, FR-041, FR-005a
- [ ] T223 [P] [US2] Storyboard components in `frontend/src/components/SceneCard.tsx`, `frontend/src/components/ElementEditor.tsx` and `frontend/src/components/RegenerateSceneDialog.tsx`: still preview, element and narration editing, regeneration. Narration items show the user-written marker and the unsourced label, and offer the kind switch (`set_narration_kind`) and re-sourcing (`relink_narration`), as in the script editor (`data-model.md SceneSentence.kind`, `SceneSentence.fact_ids`, `SceneSentence.origin`) — Refs: FR-039, FR-040, FR-040a, FR-029, FR-031
- [ ] T223a [US2] "Keep and adjust" in the UI (decision A3):
  - `frontend/src/components/ScriptChangedDialog.tsx` offers **Regenerate storyboard** or **Keep and adjust**, which applies `relink_script`; the storyboard screen shows it when its script is no longer the approved version;
  - mismatched scenes are flagged in `frontend/src/components/SceneCard.tsx`.

  Refs: FR-004, FR-035, FR-041

### Checkpoint for User Story 2

- [ ] T224 [P] [US2] `gpu` benchmark `sc019` in `backend/tests/eval/test_sc019_storyboard.py`: storyboard generated in ≤ 5 min after script approval — Refs: SC-019
- [ ] T225 [US2] Run `scripts/check.sh --eval`, `npm --prefix frontend run e2e`, quickstart "User Story 2" and T224; report the results and stop for owner approval before any merge — Refs: FR-034, FR-035, FR-039, FR-040a, FR-041, SC-019

---

## Phase 4: User Story 3 — Narrated whiteboard video (P3) — branch `001-phase-4-us3-video`

**Goal**: Turn the approved storyboard into scene audio, subtitles, a timing plan, segments drawn
by the hand, a preview, and a final full-HD MP4 with an SRT file and the attribution card.

**Independent test**: User Story 3 "Independent Test" and quickstart "User Story 3", from an
approved 6-scene fixture storyboard. Until Polish the video uses the placeholder hand (plan Risks).

- [ ] T226 [US3] Create branch `001-phase-4-us3-video` from an up-to-date `main` (after the Phase 3 merge); no files change — Refs: Development Workflow

### Tests for User Story 3 (write first, confirm they fail)

- [ ] T227 [P] [US3] Unit tests for word timings (`data-model.md SceneAudio.word_timings`, `SceneAudio.alignment_source`), in `backend/tests/unit/test_word_timings.py`:
  - phoneme sample counts ÷ 22,050 give word start and end times;
  - sequence alignment maps expanded tokens such as "12.5%" back to the written token;
  - a mismatch above 1 % triggers the phoneme-count fallback, which is recorded.

  Refs: FR-052, SC-013
- [ ] T228 [P] [US3] Unit tests for scene audio assembly (`data-model.md SceneAudio.duration_s`, `SceneAudio.sentence_spans`), in `backend/tests/unit/test_scene_audio.py`:
  - lead-in + sentences joined by 250 ms pauses + tail;
  - padded to whole frames;
  - sentence spans are exact;
  - the measured duration is used.

  Refs: FR-049, FR-050
- [ ] T229 [P] [US3] Hypothesis tests for the cue builder (`data-model.md SubtitleCues.cues`), in `backend/tests/unit/test_cues.py`:
  - ≤ 2 lines of ≤ 42 characters; ≥ 1 s on screen; no overlap;
  - text matches the narration word for word;
  - splits prefer sentence, then clause, then word boundaries;
  - a cue starts at its first word's start;
  - global time = scene offset + local time.

  Refs: FR-052, FR-054, SC-013
- [ ] T230 [P] [US3] Hypothesis tests for the timing planner (`data-model.md TimingPlan`; [contracts/visual-spec.md § TimingPlan](contracts/visual-spec.md)), in `backend/tests/unit/test_timing.py`:
  - scene length = lead-in + narration + tail + transition, rounded up to whole frames at 30 fps;
  - an element bound to a sentence starts when that sentence starts;
  - ink speed is clamped to 300–2,400 px/s, text to 6–25 characters/s;
  - drawing may stretch to at most narration end + 1 s; beyond that the plan returns `density_warning`;
  - narration is never cut;
  - the hand leaves after 1 s idle.

  Refs: FR-050, SC-014, FR-046
- [ ] T231 [P] [US3] Unit tests for the duration guard (`data-model.md Render.duration_s`), in `backend/tests/unit/test_render_rules.py`:
  - a measured total, including the attribution card, above 300 s stops the job before rendering with `duration_exceeded`;
  - a final export over 300 s is refused.

  Refs: FR-057
- [ ] T232 [P] [US3] Unit tests for render state (`data-model.md Render.state`, `Render.approval_id`), in `backend/tests/unit/test_render_state.py`:
  - the approval must be valid when the job starts and when it completes;
  - a render is refused with `audio_required` unless every scene of the approved storyboard version has audio (decision A2);
  - only `complete` renders are offered.

  Refs: FR-059, FR-003, FR-051
- [ ] T233 [P] [US3] Unit tests for the attribution card and SRT, in `backend/tests/unit/test_attribution_srt.py`:
  - the card shows the title, the author(s) where known, and the source (URL or "uploaded PDF");
  - SRT cues use global times.

  Refs: FR-064, FR-053
- [ ] T234 [P] [US3] Unit tests for the per-scene cache key chain (research R9), in `backend/tests/unit/test_scene_cache_chain.py`:
  - chain: visual plan → audio → cues → timing plan → segment;
  - a change in one scene invalidates only that scene's chain;
  - the attribution key and the final key are covered.

  Refs: FR-058, Principle IV
- [ ] T235 [P] [US3] Sidecar protocol tests, in `tts-sidecar/tests/test_protocol.py`:
  - JSON lines in and out;
  - WAV PCM at 22,050 Hz mono;
  - alignment data per sentence;
  - malformed input returns an error;
  - a `version` command.

  Refs: FR-049
- [ ] T236 [P] [US3] `SpeechPort` contract suite for the fake and the Piper adapter, in `backend/tests/contract/test_speech_port.py`: a crashed sidecar is restarted; cancellation works; no network is used — Refs: FR-049, NFR-001, Principle IV
- [ ] T237 [P] [US3] Renderer frame tests, in `backend/tests/integration/test_render_frames.py`, with golden frames in `backend/tests/fixtures/golden/frames/`:
  - frame-exact golden frames at chosen indices;
  - during a stroke, the hand's tip pixel equals the `getPosTan` point;
  - the hand leaves after 1 s idle;
  - one hand asset across scenes;
  - text reveal, hatching, and the end states of fade and board wipe;
  - identical output across runs.

  Refs: FR-045, FR-046, FR-047, FR-048
- [ ] T238 [P] [US3] FFmpeg encoder tests, in `backend/tests/integration/test_encode_ffmpeg.py`:
  - segments are `yuv420p` with a closed GOP;
  - concatenation uses stream copy, with no re-encode;
  - audio is muxed as AAC-LC at 48 kHz;
  - `ffprobe` confirms width, height, fps, codecs and duration;
  - preview is ≤ 960×540, final is 1920×1080 at 30 fps.

  Refs: FR-055, FR-056, SC-011
- [ ] T239 [P] [US3] Media pipeline integration test (fake LLM, fake speech, Skia, FFmpeg; default group), in `backend/tests/integration/test_media_pipeline.py`:
  - **Generate audio** on its own (decision A2): every scene's audio can be fetched, and no render job is started;
  - **Render preview** before audio exists is refused with `audio_required`;
  - once started, the preview has narration, burned-in subtitles and the hand drawing;
  - the SRT file is exported, and the attribution card comes last;
  - without a valid storyboard approval, both steps are refused with `approval_required`;
  - time this test when written; if it takes more than a few seconds, ask the owner about moving it to `eval`.

  Refs: FR-003, FR-049, FR-051, FR-053, FR-055, FR-064
- [ ] T240 [P] [US3] `eval` integration test that videos contain no original figure, in `backend/tests/integration/test_no_figures_in_video.py`. It renders a full 1920×1080 video, so it is marked `@pytest.mark.eval` (owner decision, 2026-12-15): it runs at checkpoints through `scripts/check.sh --eval`, not in the default suite:
  - frames sampled from preview and final videos are compared with the article's figure crops by perceptual difference (Pillow only);
  - render inputs carry no figure blob.

  Refs: SC-022, FR-021a, FR-065
- [ ] T241 [P] [US3] API contract tests for the audio and render endpoints, in `backend/tests/contract/test_api_us3.py`:
  - `POST audio/generate`, `GET audio`, `audio.wav` (decision A2);
  - `409 audio_required` on preview and final;
  - the renders list, in which only `complete` renders are playable;
  - `video.mp4` with Range requests;
  - `subtitles.srt`.

  Refs: FR-051, FR-053, FR-059
- [ ] T242 [P] [US3] Vitest test for the render screen, in `frontend/tests/render.test.tsx`:
  - a **Generate audio** button; per-scene audio players appear when audio is ready; **Render preview** stays disabled until then (decision A2);
  - preview player and export button;
  - only complete renders are playable;
  - messages for `density_warning` and `duration_exceeded`.

  Refs: FR-051, FR-057, FR-059
- [ ] T243 [P] [US3] Playwright test with fakes, in `frontend/e2e/us3-video.spec.ts`: with the storyboard not yet approved, **Generate audio** and **Render preview** are refused (`approval_required`); after approval, generate audio, play one scene, render the preview, export the final video, then download the MP4 and SRT — Refs: FR-003, FR-051, FR-053, FR-055, FR-056

### Implementation for User Story 3

- [ ] T244 [US3] Update `THIRD_PARTY_LICENSES.md`:
  - record piper-tts 1.9.1 with `[alignment]`, espeak-ng, onnxruntime and onnx (sidecar);
  - confirm FFmpeg (system executable);
  - record Atkinson Hyperlegible (OFL-1.1);
  - record the placeholder hand (project-owned, development only).

  Refs: Principle II, FR-044
- [ ] T245 [US3] Pin `piper-tts[alignment]==1.9.1` in `tts-sidecar/pyproject.toml`; JSON-lines loop in `tts-sidecar/src/rwb_tts_sidecar/__main__.py`; per-sentence synthesis with `include_alignments=True` in `tts-sidecar/src/rwb_tts_sidecar/synth.py` — Refs: FR-049, Principle II
- [ ] T246 [US3] Voice alignment patch, run once after the checksum check, with the patched file's sha256 pinned in `backend/models.lock`, in `backend/src/rwb/adapters/model_setup/voice_patch.py` (placement per [Resolved issue A5](#resolved-issues)) — Refs: NFR-001a, SC-013
- [ ] T247 [US3] Words-per-minute calibration at setup, stored with the voice install and used by `backend/src/rwb/domain/durations.py` when present; extends `backend/src/rwb/application/model_setup.py` ([Resolved issue A5](#resolved-issues)) — Refs: FR-030, SC-012
- [ ] T248 [P] [US3] `SceneAudio`, the word-timing mapping and the fallback in `backend/src/rwb/domain/audio.py` — Refs: FR-050, FR-052
- [ ] T249 [P] [US3] Cue builder and SRT formatting in `backend/src/rwb/domain/cues.py` — Refs: FR-052, FR-053, FR-054
- [ ] T250 [P] [US3] Timing planner `plan_timing` (`data-model.md TimingPlan`) in `backend/src/rwb/domain/timing.py` — Refs: FR-050, SC-014
- [ ] T251 [P] [US3] `Attribution` in `backend/src/rwb/domain/attribution.py` — Refs: FR-064
- [ ] T252 [P] [US3] `Render` entity and rules (`data-model.md Render.kind`, `Render.storyboard_id`, `Render.approval_id`, `Render.segment_keys`, `Render.state`, `Render.duration_s`, `Render.verified`) in `backend/src/rwb/domain/render.py`: duration guard, audio precondition (`audio_required`; decision A2), approval validity at start and at completion, state transitions — Refs: FR-057, FR-059, FR-003, FR-051
- [ ] T253 [US3] Extend `backend/src/rwb/domain/caching.py` with the per-scene key chain helpers; extend `backend/src/rwb/domain/project.py` with the `audio_ready`, `previewed` and `exported` stages (decision A2) — Refs: FR-058, FR-002
- [ ] T254 [P] [US3] Ports:
  - `SpeechPort` in `backend/src/rwb/ports/speech.py`;
  - `EncoderPort` in `backend/src/rwb/ports/encoder.py`;
  - add `render_segment` and `render_attribution` to `backend/src/rwb/ports/render.py`.

  Refs: Principle IV
- [ ] T255 [US3] Piper sidecar client in `backend/src/rwb/adapters/speech_piper/client.py`: spawns the sidecar from its own environment, talks JSON lines, restarts it on crash, cancels — Refs: FR-049
- [ ] T256 [P] [US3] Fake speech adapter (deterministic WAV and alignments) in `backend/src/rwb/adapters/fakes/speech.py` — Refs: Principle V
- [ ] T257 [P] [US3] Placeholder hand asset in `assets/hand/placeholder.png`, with tip-anchor metadata marked `PLACEHOLDER` in `assets/hand/hand.json`. It must be project-owned and made without image generation ([Open issue A14](#open-issues)) — Refs: FR-046, FR-047
- [ ] T258 [P] [US3] Atkinson Hyperlegible font files and the OFL text in `assets/fonts/atkinson-hyperlegible/` — Refs: FR-044, FR-053
- [ ] T259 [US3] Persistent board surface in `backend/src/rwb/adapters/render_skia/board.py`: progressive strokes with `PathMeasure.getSegment`, glyph-by-glyph text reveal, hatching — Refs: FR-045
- [ ] T260 [US3] Hand compositing in `backend/src/rwb/adapters/render_skia/hand.py`:
  - marker tip anchored at the `getPosTan` point, with a tilt from the tangent;
  - eased travel of ≤ 0.4 s between items;
  - leaves the frame after 1 s idle;
  - one shared asset.

  Refs: FR-046, FR-047
- [ ] T261 [P] [US3] Transitions in `backend/src/rwb/adapters/render_skia/transitions.py`: cut, fade through white, board wipe, each contained within its own scene (Interpretation 2) — Refs: FR-048, FR-058
- [ ] T262 [P] [US3] Subtitle burn-in (Atkinson Hyperlegible, inside the bottom band) in `backend/src/rwb/adapters/render_skia/subtitles.py` — Refs: FR-053
- [ ] T263 [US3] Frame loop in `backend/src/rwb/adapters/render_skia/segment.py`: `render_segment` executes a `TimingPlan` into a `FrameSink`, and `render_attribution` draws the card — Refs: FR-045, FR-064
- [ ] T264 [P] [US3] FFmpeg segment writer in `backend/src/rwb/adapters/encode_ffmpeg/writer.py`: raw RGBA frames on stdin; libx264 with the settings in [contracts/visual-spec.md](contracts/visual-spec.md); closed GOP — Refs: FR-055, FR-056
- [ ] T265 [P] [US3] Mux step in `backend/src/rwb/adapters/encode_ffmpeg/mux.py`: concat demuxer with stream copy, one AAC-LC 48 kHz encode, `+faststart` — Refs: FR-056, FR-058
- [ ] T266 [P] [US3] `ffprobe` wrapper in `backend/src/rwb/adapters/encode_ffmpeg/probe.py` — Refs: SC-011
- [ ] T267 [US3] Migration `0004` (renders) in `backend/src/rwb/adapters/storage_sqlite/migrations/` — Refs: FR-060
- [ ] T268 [US3] Generate-audio use case in `backend/src/rwb/application/media_generation.py`. It is a user-started heavy job of its own (decision A2):
  - calls the `require_approved_storyboard()` gate first and records the storyboard version in `Job.inputs`;
  - one unit each per scene for audio, cues and timing plan, all cached;
  - ends at `audio_ready` without starting any render;
  - if the measured total exceeds 300 s, ends with `duration_exceeded`, so no render can start;
  - on `density_warning`, stops the scene with an actionable message.

  Refs: FR-003, FR-049, FR-050, FR-051, FR-052, FR-057
- [ ] T269 [US3] Rendering use case in `backend/src/rwb/application/rendering.py`:
  - refuses with `audio_required` unless audio exists for every scene of the approved storyboard version, and records that version in `Job.inputs` (decisions A2, A4);
  - one unit per scene segment, plus the attribution segment;
  - concatenate and mux; write the SRT;
  - verify with `ffprobe`;
  - mark the render `complete` only after verification and an approval re-check.

  Refs: FR-051, FR-055, FR-056, FR-058, FR-059, FR-064
- [ ] T270 [US3] Worker handlers in `backend/src/rwb/worker/handlers_us3.py`: `generate_media`, `render_preview` and `render_final`, all heavy, each started by the user; no handler enqueues another (decision A2) — Refs: FR-005a, FR-051
- [ ] T271 [US3] Router in `backend/src/rwb/api/routers/render.py`: `audio/generate`, `audio` status, `audio.wav`, preview and final (both with `audio_required`), renders, `video.mp4` with Range, `subtitles.srt` (decision A2) — Refs: FR-051, FR-053, FR-055, FR-056, FR-059
- [ ] T272 [US3] Render screen in `frontend/src/app/project/render/page.tsx` and `frontend/src/components/ScenePlayer.tsx`:
  - **Generate audio**, then the per-scene players, then **Render preview** and export as separate actions (decision A2);
  - renders list;
  - messages.

  Refs: FR-051, FR-055, FR-056, FR-057, FR-059

### Checkpoint for User Story 3

- [ ] T272a [US3] Write the SC-013 annotation protocol in `backend/tests/eval/sc013_annotation_protocol.md` (decision A9): how word onsets are marked by hand on the stored WAV, the required precision, a second review pass, the file format, and when to re-annotate (drift-check failure, voice or Piper change) — Refs: SC-013
- [ ] T272b [US3] Capture the SC-013 golden set in `backend/tests/fixtures/eval/sc013_golden/` (decision A9):
  - 3 scenes of project-written narration, including numbers and a symbol;
  - the sidecar output (WAV plus alignment data) captured once with the pinned voice and synthesis parameters;
  - the hand-annotated word onsets, made by following the protocol.

  Refs: SC-013, FR-052
- [ ] T273 [US3] SC-013 golden-set check, **without** the `gpu` marker, in `backend/tests/eval/test_sc013_golden.py` (decision A9). It feeds the stored sidecar output through the product's word-timing and cue pipeline. Every cue must start within 0.25 s of the annotated onset of its first word, and cue text must match the narration word for word — Refs: SC-013, FR-052
- [ ] T273a [P] [US3] `gpu` drift check in `backend/tests/eval/test_sc013_drift.py`: re-synthesizes the 3 golden scenes with the installed voice and fails when the output no longer matches the stored output, so the golden set is re-annotated after a voice or Piper change — Refs: SC-013
- [ ] T274 [P] [US3] `gpu` benchmarks `sc020` and `sc021` in `backend/tests/eval/test_sc020_sc021_render.py`:
  - preview ready ≤ 5 min after storyboard approval, measured with **Generate audio** and **Render preview** started back to back (decision A2);
  - final ready ≤ 20 min, reusing the audio and segments.

  Refs: SC-020, SC-021
- [ ] T275 [P] [US3] `gpu` SC-001 acceptance run in `backend/tests/eval/test_sc001_acceptance.py`, with the placeholder hand:
  - a 30–60 s video with ≥ 2 technical diagrams and ≥ 1 illustration;
  - English narration and subtitles;
  - SC-011 checks via `ffprobe`;
  - SC-012: length within ±15 % of the target;
  - SC-014: drawing ends ≤ 1 s after narration in every scene.

  Refs: SC-001, SC-011, SC-012, SC-014
- [ ] T276 [US3] Run `scripts/check.sh --eval` (which runs the `eval` test T240), `npm --prefix frontend run e2e`, quickstart "User Story 3" and T272a–T275; report the results (noting that hand realism is verified in Polish) and stop for owner approval before any merge — Refs: FR-045, FR-046, FR-049, FR-052, FR-055, FR-056, SC-011, SC-013, SC-014, SC-022

---

## Phase 5: User Story 4 — Single-scene rebuild and resume (P4) — branch `001-phase-5-us4-rebuild-resume`

**Goal**:
- One changed scene rebuilds only its own audio, subtitles, segment and assets.
- Interrupted and waiting steps are offered on reopen and resume from the last completed unit.
- Cancellation, disk-full and GPU out-of-memory failures leave the project consistent.

**Independent test**: User Story 4 "Independent Test" and quickstart "User Story 4".

- [ ] T277 [US4] Create branch `001-phase-5-us4-rebuild-resume` from an up-to-date `main` (after the Phase 4 merge); no files change — Refs: Development Workflow

### Tests for User Story 4 (write first, confirm they fail)

- [ ] T278 [P] [US4] Unit tests for scene rebuild status, in `backend/tests/unit/test_scene_status.py`:
  - editing one scene after an export marks only that scene "needs regeneration";
  - a storyboard change after approval requires re-approval.

  Refs: FR-058, FR-004
- [ ] T279 [P] [US4] Integration test for a single-scene rebuild, in `backend/tests/integration/test_single_scene_rebuild.py`:
  - change scene 3's narration, re-approve, run **Generate audio** (only scene 3 is synthesized), then re-export (decision A2);
  - the other scenes' audio, cues, timing plans and segments are cache hits;
  - only scene 3 is rebuilt; concat and mux run again;
  - the logs show the cache hits.

  Refs: FR-058, SC-015
- [ ] T280 [P] [US4] Integration test for kill and resume at every step type (default group), in `backend/tests/integration/test_kill_resume_all_steps.py`:
  - step types: `extract`, `analyze`, `generate_script`, `regenerate_section`, `meaning_check`, `generate_storyboard`, `regenerate_scene`, `scene_still`, `generate_media`, `render_preview`, `render_final`;
  - the interrupted job is listed first;
  - a resumed job skips completed units;
  - no completed scene is redone;
  - time this test when written; if it takes more than a few seconds, ask the owner about moving it to `eval`.

  Refs: FR-061, SC-016
- [ ] T281 [P] [US4] Integration test for persistence across a restart, in `backend/tests/integration/test_restart_persistence.py`: the project reopens at the same stage with its content, edits and approvals intact — Refs: FR-060, FR-061, SC-016
- [ ] T282 [P] [US4] Integration test for a full disk, in `backend/tests/integration/test_disk_full.py`:
  - `ENOSPC` from the blob store or the FFmpeg output returns `disk_full` (507);
  - the render is marked failed and no partial file is offered;
  - earlier work stays intact.

  Refs: FR-059, NFR-004
- [ ] T283 [P] [US4] Integration test for GPU out-of-memory, in `backend/tests/integration/test_gpu_oom.py`:
  - the fake LLM raises `LlmOutOfMemory`;
  - the step fails cleanly with the job error `gpu_out_of_memory` and its message;
  - completed units are kept;
  - a retry succeeds.

  Refs: NFR-004
- [ ] T284 [P] [US4] Integration test for one-scene failure isolation, in `backend/tests/integration/test_scene_failure_isolation.py`:
  - a failing scene does not corrupt other scenes or approved work;
  - only the failed unit is retried.

  Refs: NFR-004
- [ ] T285 [P] [US4] Integration test for cancellation consistency, in `backend/tests/integration/test_cancel_consistency.py`:
  - cancelling a running render keeps the completed segments and leaves the project consistent;
  - a storyboard `PATCH` while an audio or render job is running returns `409 running_job_conflict` naming it; `confirm=true` cancels it, terminates its FFmpeg or Piper child process, and keeps the completed scene audio and segments (decision A4).

  Refs: FR-005, FR-005a
- [ ] T286 [P] [US4] Vitest test for the resume dialog, in `frontend/tests/resume-dialog.test.tsx`:
  - interrupted steps are listed first, then held steps in their original order;
  - the user can resume all, some or none;
  - steps not resumed show as not started.

  Refs: FR-005a, FR-061
- [ ] T287 [P] [US4] Vitest test for rebuild feedback, in `frontend/tests/rebuild.test.tsx`: "needs regeneration" badges on scenes, the dialog confirming cancellation of a running job, and the disk-full and out-of-memory messages — Refs: FR-058, FR-005, NFR-004
- [ ] T288 [P] [US4] Playwright test, in `frontend/e2e/us4-rebuild-resume.spec.ts`:
  - export, edit one scene, generate audio, re-export;
  - restart the backend mid-render;
  - the dialog offers the render first; resume it.

  Refs: FR-058, FR-061

### Implementation for User Story 4

- [ ] T289 [P] [US4] Scene rebuild status derived from the cache key chain in `backend/src/rwb/domain/scene_status.py` — Refs: FR-058
- [ ] T290 [US4] Expose per-scene rebuild status in `backend/src/rwb/api/routers/storyboard.py` and `backend/src/rwb/api/routers/render.py` — Refs: FR-058
- [ ] T291 [US4] Disk-full handling:
  - in `backend/src/rwb/adapters/blobstore_fs/blobstore.py`, map `ENOSPC` to `DiskFull` and clean up temp files;
  - in `backend/src/rwb/adapters/encode_ffmpeg/writer.py`, map FFmpeg output failures the same way.

  Refs: FR-059, NFR-004
- [ ] T292 [US4] Unit-level failure isolation and retry of only the failed unit in `backend/src/rwb/worker/runner.py` — Refs: NFR-004, FR-061
- [ ] T293 [US4] Clean cancellation of running audio and render jobs, whether from the queue or through `confirm=true` (decision A4), in `backend/src/rwb/worker/runner.py` and `backend/src/rwb/application/rendering.py`: terminate the FFmpeg and Piper child processes, keep the completed scene audio and segments, and mark the render `cancelled` — Refs: FR-005, FR-005a, FR-059
- [ ] T294 [US4] Resume dialog shown when the app opens, in `frontend/src/components/ResumeDialog.tsx`, mounted in `frontend/src/components/AppShell.tsx` — Refs: FR-005a, FR-061
- [ ] T295 [P] [US4] Rebuild feedback: scene badges in `frontend/src/components/SceneCard.tsx`; `ConfirmCancelDialog` (T173a) reused for render cancellation; messages for disk full and out-of-memory in `frontend/src/app/project/render/page.tsx` — Refs: FR-058, FR-005, NFR-004

### Checkpoint for User Story 4

- [ ] T296 [P] [US4] `gpu` benchmark `sc015` in `backend/tests/eval/test_sc015_rebuild.py`: after one scene changes, **Generate audio** plus the final export take ≤ 35 % of the original full export (audio plus final render), and the 5 unchanged scenes are reused — Refs: SC-015
- [ ] T297 [US4] Run `scripts/check.sh --eval`, `npm --prefix frontend run e2e`, quickstart "User Story 4" and T296; report the results and stop for owner approval before any merge — Refs: FR-058, FR-061, NFR-004, SC-015, SC-016

---

## Phase 6: User Story 5 — Any public article URL (P5) — branch `001-phase-6-us5-urls`

**Goal**: Fetch PDF and HTML articles safely and respectfully. Extract them with no site-specific
code into the same `Article` form, reject anything that is not public or not an article, and
continue exactly as for an upload.

**Independent test**: User Story 5 "Independent Test" and quickstart "User Story 5":
- automated runs against the local test web server (no internet);
- a manual live run on 20 articles from ≥ 10 sites.

- [ ] T298 [US5] Create branch `001-phase-6-us5-urls` from an up-to-date `main` (after the Phase 5 merge); no files change — Refs: Development Workflow

### Fixtures for User Story 5

- [ ] T299 [P] [US5] Local test web server with an injectable DNS resolver and a per-request log (to check order and concurrency), in `backend/tests/fixtures/web/server.py`, exposed through `backend/tests/integration/conftest.py` — Refs: Principle V, NFR-009
- [ ] T300 [P] [US5] HTML fixture corpus in `backend/tests/fixtures/html/` (synthetic pages, no third-party content):
  - articles with headings, without headings, and with lists, figures and tables;
  - metadata via `citation_*`, JSON-LD, OpenGraph and Dublin Core;
  - boilerplate (navigation, ads, comments, related links, cookie notices);
  - a script-only page and a pagination page;
  - a page with MathML and TeX formulas and a reference list (decisions A10, A11);
  - 10 non-article pages (home, listing, search, error, short);
  - 10 sign-in, paywall, teaser and `isAccessibleForFree:false` pages;
  - a non-English page, a > 10 MB page, a > 60,000-word page, and a page declaring a full-text PDF.

  Refs: FR-013, FR-025a, FR-026, SC-007, SC-008
- [ ] T301 [P] [US5] robots.txt fixtures in `backend/tests/fixtures/robots/`:
  - allow; disallow for our agent; wildcard rules; `Crawl-delay`;
  - 404 and 410;
  - 401, 403 and 500; timeout; > 5 redirects;
  - HTML body; unparseable; > 500 KiB.

  Refs: FR-010, SC-009
- [ ] T301a [P] [US5] Benchmark HTML article (decision A8): an openly licensed public English article of about 3,000–5,000 words with 2–4 figures (spec Benchmark Conditions). Commit the page and its figure images under `backend/tests/fixtures/corpus/open/benchmark-article/`, record it in `MANIFEST.toml`, and serve it from the T299 test server — Refs: SC-002, SC-018, Principle II

### Tests for User Story 5 (write first, confirm they fail; security boundary)

- [ ] T302 [P] [US5] **Security boundary**: unit tests for the URL policy, in `backend/tests/unit/test_url_policy.py`. Must fail before T319 is started.
  - Only `http`/`https`.
  - URLs with credentials are rejected with `url_has_credentials`.
  - IDNA normalization.
  - IP literals must be public.

  Refs: FR-008, Principle VI, SC-010
- [ ] T303 [P] [US5] **Security boundary**: unit tests for IP classification, in `backend/tests/unit/test_ip_policy.py`. Must fail before T320 is started.
  - Blocked: private, loopback, link-local, multicast, reserved, unspecified, CGNAT 100.64.0.0/10, IPv4-mapped and NAT64 forms of these, `169.254.169.254`, `fd00:ec2::254`.
  - If any resolved address is blocked, the URL is rejected.

  Refs: FR-008, SC-010
- [ ] T304 [P] [US5] **Security boundary**: fetcher integration tests, in `backend/tests/integration/test_fetcher.py`. Must fail before T321–T322 are started.
  - Connects to the validated IP even when DNS changes its answer (rebinding resolver); the original Host and SNI are kept.
  - At most 5 redirects; each hop is re-validated; a redirect to a private address or another scheme is stopped; a new host triggers a robots check.
  - 30 s deadline, tested with a fake clock.
  - Caps on decompressed bytes, including a gzip bomb: 50 MB PDF, 10 MB HTML, 10 MB image, 500 KiB robots.txt.
  - The format comes from the bytes, not from `Content-Type`; unsupported types, including SVG images, are rejected.
  - No cookies, auth headers or referrer are sent; the User-Agent is honest; proxy environment variables are ignored.

  Refs: FR-008, FR-009, FR-010, NFR-007, SC-010
- [ ] T305 [P] [US5] **Security boundary**: robots matrix tests (outcome table in research R10; `data-model.md Source.robots_outcome`, `Source.robots_checked_at`), in `backend/tests/integration/test_robots.py`. Must fail before T323 is started.
  - disallowed or unreadable → zero page requests;
  - absent → only the page and its direct images, one at a time;
  - `Crawl-delay` is honoured, capped at 10 s;
  - the outcome is recorded and never treated as permission to reuse.

  Refs: FR-010, FR-065, SC-009
- [ ] T305a [P] [US5] Unit tests for the intake lifecycle (`data-model.md Intake.state`, `Intake.full_text_pdf_offer`, `Intake.choice`, `Intake.refetch_project_id`; decision A1), in `backend/tests/unit/test_intake.py`:
  - `created → fetching → checking → accepted`, with `needs_choice` when a full-text PDF is declared;
  - reaching `needs_choice` completes the current `intake_url` job; the user's choice starts a new one and `Intake.job_id` points to it;
  - every failing check leads to `rejected`;
  - an accepted or rejected intake is terminal;
  - a re-fetch intake targets an existing project.

  Refs: FR-007, FR-016, FR-020, SC-010
- [ ] T306 [P] [US5] **Security boundary**: politeness tests using the request log, in `backend/tests/integration/test_politeness.py`. Must fail before T324 is started: at most one request at a time per site; only the page, its robots.txt and its figure images are requested — Refs: NFR-009, SC-009
- [ ] T307 [P] [US5] Access-check tests, in `backend/tests/integration/test_access_checks.py`:
  - 401/402/403, `isAccessibleForFree:false`, a password field, or a teaser with a sign-in/subscribe prompt → `not_publicly_accessible`;
  - no retry by any other route;
  - ≥ 9 of 10 fixtures are detected, and the rest are stopped by the meaningful-article check.

  Refs: FR-009, SC-008
- [ ] T308 [P] [US5] HTML extraction corpus tests (`data-model.md Source.multipage_warning`, `HtmlLocation`, `Article.meaningful_check`, `Article.references`, `ContentBlock.has_formula`), in `backend/tests/integration/test_extract_html.py`:
  - boilerplate removed and order kept; metadata merged;
  - no headings → the title stands in as the section heading;
  - `HtmlLocation` offsets are correct;
  - the reference section becomes `Article.references`; MathML and TeX blocks are marked `has_formula` (decisions A10, A11);
  - script-only page → `script_only_page`; pagination → multipage warning;
  - non-English → `not_english`; > 60,000 words → `article_too_long`;
  - listing → `no_article_found` with a reason;
  - no scripts, styles, iframes, forms or handlers in the stored `Article`.

  Refs: FR-013, FR-014, FR-015, FR-017, FR-019, FR-022, FR-025a, FR-026, SC-007
- [ ] T309 [P] [US5] Unit test that the extraction code is source-independent, in `backend/tests/unit/test_source_independence.py`: no domain names or site rules in `adapters/extract_html/`, `adapters/fetch_http/` or `application/` — Refs: FR-007, NFR-008
- [ ] T310 [P] [US5] Tests for the full-text PDF offer (`data-model.md Source.full_text_pdf_offer`, `Intake.full_text_pdf_offer`, `Intake.choice`), in `backend/tests/integration/test_full_text_offer.py`:
  - detected from `citation_pdf_url` or a clearly labelled link, the same way on every site;
  - the intake pauses in `needs_choice`: its `intake_url` job completes and the event `intake.needs_choice` is sent; `POST /api/intakes/{id}/choice` enqueues a new `intake_url` job and updates `Intake.job_id`; a choice for an intake that is not waiting returns `409 intake_not_awaiting_choice` (decision A1);
  - choosing the PDF fetches it through the same fetcher and runs every check on it; choosing the page continues the page's checks.

  Refs: FR-016
- [ ] T311 [P] [US5] Figure-fetching tests, in `backend/tests/integration/test_fetch_figures.py`:
  - at most 30 images of at most 10 MB each, under the same rules as the page;
  - failures are reported as "not extracted";
  - `Crawl-delay` is honoured;
  - a `fetch_figures` job interrupted by a restart is listed first and, when resumed, skips the images already fetched.

  Refs: FR-021, NFR-009, FR-061, SC-016
- [ ] T312 [P] [US5] URL intake integration tests (decision A1), in `backend/tests/integration/test_intake_url.py`:
  - while its checks run, the intake does not appear in `GET /api/projects`;
  - a PDF URL ends with a project that behaves exactly like an upload, with page references; an HTML URL gives the same metadata view; the Project, Source and Article are created in one transaction;
  - every URL case in the SC-010 set (unreachable, not found, timed out, unsupported type, credentials, private address, redirect to private, too many redirects, script-only) is rejected with its specific code, on the job and in `intake.rejected`, with no paths; the intake record and every fetched blob are deleted, and no project exists;
  - an intake interrupted by a restart is offered for resume like any other job.

  Refs: FR-007, FR-011, FR-061, SC-010
- [ ] T313 [P] [US5] Re-fetch tests (`data-model.md Source.version`, `Source.final_url`, `Source.retrieved_at`, `Approval.revoked_reason`, `Intake.refetch_project_id`), in `backend/tests/integration/test_refetch.py`:
  - the saved copy is used and nothing is re-fetched silently;
  - a re-fetch runs the full intake checks; if any fails, the project is unchanged and the error is shown (decision A1);
  - a successful re-fetch increments `Source.version` and revokes every approval with `source_refetched`;
  - the final URL and retrieval time are stored.

  Refs: FR-020
- [ ] T314 [P] [US5] Fetcher port contract suite for the fake and real fetchers, in `backend/tests/contract/test_fetcher_port.py` — Refs: Principle IV
- [ ] T314a [P] [US5] `IntakeRepository` contract tests for the fake and SQLite adapters (create, get, update state, delete), in `backend/tests/contract/test_intake_repo.py` — Refs: Principle IV, SC-010
- [ ] T315 [P] [US5] API contract tests, in `backend/tests/contract/test_api_us5.py` (decision A1):
  - `POST /api/intakes`, `GET` and `DELETE /api/intakes/{id}`, `POST /api/intakes/{id}/choice` with `409 intake_not_awaiting_choice`;
  - `GET /api/jobs/{job_id}`, and the `intake.needs_choice`, `intake.accepted` and `intake.rejected` events;
  - `source/refetch` returning `202 {intake, job}`;
  - an HTML `SourceRefView` with `url` and `section_heading`.

  Refs: FR-007, FR-016, FR-020, FR-062
- [ ] T316 [P] [US5] Vitest tests, in `frontend/tests/url-input.test.tsx`:
  - the URL input shows the intake's progress; a rejection shows the specific message for its error code, and no project appears (decision A1);
  - the full-text PDF choice while the intake waits;
  - HTML references showing the URL, heading and excerpt;
  - re-fetch confirmation;
  - the multipage warning.

  Refs: FR-011, FR-016, FR-062
- [ ] T317 [P] [US5] Playwright test against the local fixture server, in `frontend/e2e/us5-url.spec.ts`: an HTML article URL reaches the same metadata view as a PDF; rejected URLs show the right messages and never appear in the project list — Refs: FR-007, FR-011, SC-010

### Implementation for User Story 5

- [ ] T318 [US5] Record Protego and trafilatura ≥ 1.8 with its dependencies (lxml, htmldate, courlan, justext, charset-normalizer) in `THIRD_PARTY_LICENSES.md` (confirm each), then add them to `backend/pyproject.toml` — Refs: Principle II, FR-044
- [ ] T319 [P] [US5] URL policy in `backend/src/rwb/adapters/fetch_http/url_policy.py` — Refs: FR-008
- [ ] T320 [P] [US5] IP policy in `backend/src/rwb/adapters/fetch_http/ip_policy.py`; injectable resolver in `backend/src/rwb/adapters/fetch_http/resolver.py` — Refs: FR-008
- [ ] T321 [US5] httpx transport in `backend/src/rwb/adapters/fetch_http/transport.py` that connects to the pinned IP with `trust_env=False` while keeping the original Host and SNI — Refs: FR-008, FR-009
- [ ] T322 [US5] Fetcher in `backend/src/rwb/adapters/fetch_http/fetcher.py`:
  - manual redirects;
  - deadline;
  - streamed caps on decompressed bytes;
  - format sniffing;
  - identity headers, with no cookies, auth or referrer;
  - status-based access mapping.

  Refs: FR-008, FR-009, NFR-007
- [ ] T323 [US5] robots.txt handling in `backend/src/rwb/adapters/fetch_http/robots.py`: Protego, the research R10 outcome table, one check per host per source — Refs: FR-010
- [ ] T324 [US5] Politeness in `backend/src/rwb/adapters/fetch_http/politeness.py`: requests serialized per site, `Crawl-delay` honoured (capped at 10 s), and the absent-robots scope restriction — Refs: NFR-009, FR-010
- [ ] T325 [P] [US5] Ports in two files:
  - `Fetcher` port in `backend/src/rwb/ports/fetcher.py`;
  - extend `backend/src/rwb/ports/extractor.py` with `extract_html`.

  Refs: Principle IV, FR-018
- [ ] T325a [US5] `Intake` entity and lifecycle (`data-model.md Intake.requested_url`, `Intake.state`, `Intake.job_id`, `Intake.full_text_pdf_offer`, `Intake.choice`, `Intake.refetch_project_id`; decision A1) in `backend/src/rwb/domain/intake.py` — Refs: FR-007, FR-016, FR-020
- [ ] T325b [US5] `IntakeRepository` in four places:
  - the port in `backend/src/rwb/ports/storage.py`;
  - the SQLite adapter in `backend/src/rwb/adapters/storage_sqlite/intake_repo.py`;
  - migration `0005` (intakes) in `backend/src/rwb/adapters/storage_sqlite/migrations/`;
  - the in-memory fake in `backend/src/rwb/adapters/fakes/storage.py`.

  Refs: Principle IV, SC-010
- [ ] T326 [US5] HTML metadata merge in `backend/src/rwb/adapters/extract_html/metadata.py`: `citation_*`, JSON-LD, OpenGraph, Dublin Core, then trafilatura/htmldate — Refs: FR-014, NFR-008
- [ ] T327 [US5] HTML extraction in `backend/src/rwb/adapters/extract_html/extract.py`: trafilatura XML from the HTML string becomes sections, blocks, figures and tables, each with an `HtmlLocation`. The reference section becomes `Article.references`, and MathML/TeX blocks get `has_formula` (decisions A10, A11). No network access and no script execution — Refs: FR-013, FR-018, FR-019, FR-025a, FR-026
- [ ] T328 [P] [US5] Page signals in `backend/src/rwb/adapters/extract_html/signals.py`: paywall or sign-in, script-only, multipage, full-text PDF offer — Refs: FR-009, FR-016, FR-022
- [ ] T329 [P] [US5] Fake fetcher in `backend/src/rwb/adapters/fakes/fetcher.py` — Refs: Principle V
- [ ] T330 [US5] Extend `backend/src/rwb/domain/source.py` with URL sources (`data-model.md Source.requested_url`, `Source.final_url`, `Source.retrieved_at`, `Source.robots_checked_at`, `Source.robots_outcome`, `Source.access_check`, `Source.full_text_pdf_offer`, `Source.multipage_warning`); add `source_refetched` revocation to `backend/src/rwb/domain/approvals.py` — Refs: FR-010, FR-020
- [ ] T331 [US5] URL intake use case in `backend/src/rwb/application/intake.py` (decision A1):
  - creates the intake after synchronous URL validation;
  - fetch → route by detected format (PDF to `extract_pdf`, HTML to `extract_html`) → language and meaningful-article checks;
  - when a full-text PDF is declared, sets `needs_choice`, completes the job and sends `intake.needs_choice`; the user's choice enqueues a new `intake_url` job that continues from the saved fetch;
  - on success, creates the Project, Source and Article in one transaction and deletes the intake; figures stay reference-only;
  - on rejection, deletes the intake and every fetched blob, keeping only the path-free error on the job.

  Refs: FR-007, FR-011, FR-016, FR-017, FR-018, FR-021a, SC-010
- [ ] T332 [P] [US5] Figure fetching use case (`fetch_figures`, light job) in `backend/src/rwb/application/fetch_figures.py` — Refs: FR-021, NFR-009
- [ ] T333 [US5] Re-fetch in `backend/src/rwb/application/source_versions.py` (decision A1): starts an intake with `refetch_project_id` (T331). On success it adds a new source version and revokes all approvals; on rejection it leaves the project unchanged — Refs: FR-020
- [ ] T334 [US5] Worker handlers in `backend/src/rwb/worker/handlers_us5.py`: `intake_url` (light lane; decision A1) and `fetch_figures` — Refs: FR-005a, NFR-009
- [ ] T335 [US5] Extend `backend/src/rwb/api/routers/projects.py`: `source/refetch` returns `202 {intake, job}` (decision A1) — Refs: FR-020
- [ ] T335a [US5] Intake API (decision A1):
  - `POST /api/intakes`, `GET` / `DELETE /api/intakes/{id}` and `POST /api/intakes/{id}/choice` (with `409 intake_not_awaiting_choice`) in `backend/src/rwb/api/routers/intakes.py`;
  - `GET /api/jobs/{job_id}` in `backend/src/rwb/api/routers/jobs.py`;
  - the `intake.needs_choice`, `intake.accepted` and `intake.rejected` events in `backend/src/rwb/api/routers/events.py`.

  Refs: FR-007, FR-011, FR-016, SC-010
- [ ] T336 [US5] Frontend changes in three files:
  - URL input, intake progress, the full-text choice and error messages in `frontend/src/app/projects/new/page.tsx` (decision A1);
  - re-fetch and the multipage warning in `frontend/src/app/project/article/page.tsx`;
  - HTML reference display in `frontend/src/components/SourceReference.tsx`.

  Refs: FR-011, FR-016, FR-020, FR-062

### Checkpoint for User Story 5

- [ ] T337 [P] [US5] `gpu` end-to-end evaluation in `backend/tests/eval/test_sc002_html_e2e.py`, using the benchmark HTML article from T301a, served by the local test server. The resulting video passes the SC-001 checks, and its references show the URL, section heading and quoted excerpt — Refs: SC-002
- [ ] T338 [P] [US5] `gpu` benchmark `sc018_html` in `backend/tests/eval/test_sc018_html.py`: from URL submission (intake) to the created project's metadata view in ≤ 1 min, using the benchmark HTML article from T301a, with network time excluded — Refs: SC-018
- [ ] T339 [US5] Manual live run, never in CI, with protocol and results in `backend/tests/eval/sc005_live_run.md`:
  - 20 public HTML articles from ≥ 10 sites, including a research repository, a blogging platform, a scientific blog and a university site;
  - no site configuration;
  - plus ≥ 10 sites for the US5 Independent Test.

  Refs: SC-005, NFR-008
- [ ] T340 [US5] Run `scripts/check.sh --eval`, `npm --prefix frontend run e2e`, quickstart "User Story 5" and T337–T339; report the results and stop for owner approval before any merge — Refs: FR-007, FR-008, FR-009, FR-010, SC-002, SC-005, SC-007, SC-008, SC-009, SC-010

---

## Phase 7: Polish — branch `001-phase-7-polish`

**Purpose**:
- Real hand asset.
- Accessibility and empty states.
- Full success-criteria sweep and benchmark report.
- Final license table.
- Diagnostics review.

- [ ] T341 Create branch `001-phase-7-polish` from an up-to-date `main` (after the Phase 6 merge); no files change — Refs: Development Workflow

### Tests for Phase 7 (write first, confirm they fail)

- [ ] T342 [P] Playwright accessibility checks (role- and label-based queries, keyboard-only operation of every screen, visible focus) in `frontend/e2e/accessibility.spec.ts` — Refs: NFR-010, SC-017
- [ ] T343 [P] Playwright acceptance flows with fakes in `frontend/e2e/acceptance.spec.ts`: PDF to final export, and URL (through intake) to final export, each generating audio before rendering — Refs: SC-001, SC-002
- [ ] T344 [P] Network audit in `backend/tests/integration/test_network_audit.py`: a full pipeline run with socket logging connects only to loopback and the fixture web server — Refs: NFR-001, NFR-002, NFR-003

### Implementation for Phase 7

- [ ] T345 Real hand asset (owner-provided, [Open issue A14](#open-issues)): `assets/hand/hand.png` (owned photo, alpha PNG) and the tip anchor in `assets/hand/hand.json`; delete `assets/hand/placeholder.png` — Refs: FR-046, FR-047
- [ ] T346 Record the hand asset's license in `THIRD_PARTY_LICENSES.md` — Refs: FR-044
- [ ] T347 Re-record the golden frames for the real hand in `backend/tests/fixtures/golden/frames/` and re-run `backend/tests/integration/test_render_frames.py` — Refs: FR-046
- [ ] T348 [P] Accessibility fixes found by T342 across `frontend/src/components/` and `frontend/src/app/` — Refs: NFR-010, SC-017
- [ ] T349 [P] Empty states (no projects, no analysis, no storyboard, no renders, setup not done) in `frontend/src/components/EmptyState.tsx`, used by the screens — Refs: SC-017
- [ ] T350 Complete the full evaluation set (decision A8): add at least 5 HTML articles to the PDF half from T103a, for at least 10 articles for SC-003, SC-004 and SC-004a.
  - Openly licensed articles go under `backend/tests/fixtures/corpus/open/`.
  - Any other article is listed with `committed = false` and fetched by `corpus/download.py`.
  - Every article is recorded in `backend/tests/fixtures/corpus/MANIFEST.toml`.

  Refs: SC-003, SC-004, SC-004a
- [ ] T351 Benchmark report generator in `backend/tests/eval/report.py`:
  - records the hardware, driver, Ollama version and `models.lock` hash;
  - collects the timings for SC-015, SC-018, SC-019, SC-020, SC-021 and NFR-005.

  Refs: NFR-005, SC-015, SC-018, SC-019, SC-020, SC-021
- [ ] T352 Finalize `THIRD_PARTY_LICENSES.md`: every "confirm at adoption" row resolved; the project license recorded if the owner has decided, otherwise left "not yet decided" (non-blocking, [Open issue A14](#open-issues)) — Refs: Principle II, FR-044, NFR-002
- [ ] T353 Diagnostics review: export diagnostics after a full run and confirm no path, secret, header or article text beyond quotes; fix any leak in `backend/src/rwb/observability/redaction.py` — Refs: NFR-006, NFR-007, FR-065

### Checkpoint for Phase 7

- [ ] T354 [P] `gpu` sweep of SC-003 and SC-004a on the full set in `backend/tests/eval/test_sc003_sc004a_full.py` — Refs: SC-003, SC-004a
- [ ] T355 [P] `gpu` responsiveness measurement under benchmark conditions in `backend/tests/eval/test_nfr005_responsiveness.py`: editing, reordering, approving and opening respond in ≤ 1 s; progress updates arrive at least every 5 s — Refs: NFR-005
- [ ] T356 Run the SC-004 reviewer protocol (`backend/tests/eval/sc004_review.md`) on the full set; if no reviewer is available, the report lists SC-004 as pending ([Open issue A16](#open-issues)) — Refs: SC-004
- [ ] T357 Re-run the SC-001 acceptance with the real hand (`backend/tests/eval/test_sc001_acceptance.py`) plus a visual review of the hand's realism — Refs: SC-001, FR-046
- [ ] T358 Run a moderated first-time-user session, with protocol and results in `backend/tests/eval/sc017_usability.md`: active time ≤ 20 min, excluding processing; if no first-time user is available, the report lists SC-017 as pending ([Open issue A16](#open-issues)) — Refs: SC-017
- [ ] T359 Run the full sweep and report the results; stop for owner approval before any merge:
  - `scripts/check.sh --eval` (which runs the `eval` tests T179 and T240), `npm --prefix frontend run e2e` and `pytest -m gpu`;
  - quickstart "Polish";
  - T354–T358;
  - the benchmark report from T351.

  Refs: SC-001, SC-002, SC-003, SC-004, SC-004a, SC-005, SC-006, SC-007, SC-008, SC-009, SC-010, SC-011, SC-012, SC-013, SC-014, SC-015, SC-016, SC-017, SC-018, SC-019, SC-020, SC-021, SC-022

---

## Dependencies & Execution Order

### Phase dependencies

| Phase | Depends on | Notes |
|---|---|---|
| 0 Setup | nothing | |
| 1 Foundational | Phase 0 merged | Blocks every story phase |
| 2 US1 (P1) | Phase 1 merged | PDF input, analysis, script |
| 3 US2 (P2) | Phase 2 merged | Needs an approved script; tests use an approved fixture script |
| 4 US3 (P3) | Phase 3 merged | Needs an approved storyboard; tests use an approved fixture storyboard |
| 5 US4 (P4) | Phase 4 merged | Rebuild and resume across all step types |
| 6 US5 (P5) | Phase 5 merged | Adds URL input; reuses the extraction, script, storyboard and video pipeline unchanged |
| 7 Polish | Phase 6 merged | |

Phases run strictly in this order. Each branch starts from `main` after the previous phase's
checkpoint has been approved and merged by the owner. No phase uses anything from a later phase.

### Within each phase

1. Create the branch.
2. Add fixtures.
3. Write the tests and run them to confirm they fail (red).
4. Record licenses before adding any dependency.
5. Implement in layer order: domain → ports → adapters → application → worker → API → frontend.
6. Run the tests until they pass (green).
7. Run `scripts/check.sh --eval` and the phase's `gpu` evaluations, then the checkpoint report.

### Security boundaries (test-first, mandatory)

| Boundary | Failing tests first | Then implementation |
|---|---|---|
| Local-server guards | T035 | T091 |
| Upload validation | T104, T105 | T149, T168 |
| SVG sanitization | T184 | T206 |
| URL fetcher (SSRF, redirects, robots, limits) | T302–T306 | T319–T324 |

---

## Parallel Examples

```bash
# Phase 1: all unit tests at once
Task: "T023 hashing/ids tests"; Task: "T024 cache key tests"; Task: "T025 job state tests"
Task: "T026 queue policy tests"; Task: "T029 system rules tests"; Task: "T031 redaction tests"

# User Story 1: domain modules (after T132)
Task: "T133 article.py"; Task: "T134 source.py"; Task: "T136 quote_match.py"
Task: "T137 number_check.py"; Task: "T140 analysis.py"; Task: "T142 durations.py"

# User Story 2: sanitizer, assets and layouts
Task: "T206 svg_sanitize.py"; Task: "T207 Tabler subset"; Task: "T208 Kalam font"
Task: "T211 layout_charts.py"; Task: "T212 layout_illustration.py"

# User Story 3: pure timing logic alongside the adapters
Task: "T248 audio.py"; Task: "T249 cues.py"; Task: "T250 timing.py"
Task: "T264 writer.py"; Task: "T265 mux.py"; Task: "T266 probe.py"

# User Story 4: failure-mode tests
Task: "T279 single-scene rebuild"; Task: "T280 kill-resume all steps"; Task: "T282 disk full"
Task: "T283 GPU OOM"; Task: "T284 scene failure isolation"

# User Story 5: security tests before any fetcher code
Task: "T302 url policy"; Task: "T303 ip policy"; Task: "T304 fetcher"; Task: "T305 robots"
```

---

## Implementation Strategy

- **First useful increment**: Phases 0–2 (User Story 1). Delivers an approved, source-referenced
  script that can be exported as text.
- **MVP acceptance scenario (SC-001)**: Phases 0–4 (User Stories 1–3).
- **Remaining MVP scope**: Phase 5 (rebuild and resume), Phase 6 (URL input), then Phase 7 (Polish).
  The spec places all of these in MVP scope.
- **At each checkpoint**: stop and report the actual results. The owner decides whether to merge.

---

## Requirement Coverage

"Implemented by" lists tasks in implementation sections. "Tested / verified by" lists test,
evaluation and checkpoint tasks.

| Requirement | Implemented by | Tested / verified by |
|---|---|---|
| FR-001 | T056, T160, T161, T168, T171 | T124, T182 |
| FR-002 | T056, T144, T176, T204, T253 | T118, T131, T182 |
| FR-003 | T143, T165a, T217, T218, T252, T268 | T027, T114, T123a, T127, T131, T182, T188, T188a, T196, T196b, T199, T232, T239, T243 |
| FR-004 | T143, T144, T165, T203, T204, T223a | T114, T115, T129, T182, T187, T188, T188a, T189, T196a, T198a, T278 |
| FR-005 | T057, T059, T074, T089, T098, T168, T173a, T176, T293, T295 | T028, T034, T040, T041, T048, T099, T285, T287 |
| FR-005a | T057, T058, T067, T074, T075, T077, T089, T098, T154, T165, T165a, T167, T170, T173a, T174, T218, T220, T221, T222, T270, T293, T294, T334 | T025, T026, T027, T038, T039, T048, T099, T123, T123a, T127, T129, T196, T196b, T197, T198a, T285, T286 |
| FR-006 | T149, T160, T168, T171 | T101, T104, T105, T182 |
| FR-007 | T325a, T331, T335a | T305a, T309, T312, T315, T317, T340 |
| FR-008 | T319, T320, T321, T322 | T302, T303, T304, T340 |
| FR-009 | T321, T322, T328 | T304, T307, T340 |
| FR-010 | T323, T324, T330 | T301, T304, T305, T340 |
| FR-011 | T055, T171, T331, T335a, T336 | T312, T316, T317 |
| FR-012 | T150, T151, T153 | T101, T120 |
| FR-013 | T327 | T300, T308 |
| FR-014 | T169, T172, T326 | T102a, T120, T128, T308 |
| FR-015 | T135, T151, T169, T172 | T102a, T108, T108a, T120, T128, T308 |
| FR-016 | T325a, T328, T331, T335a, T336 | T305a, T310, T315, T316 |
| FR-017 | T135, T331 | T107, T308 |
| FR-018 | T133, T134, T160, T325, T327, T331 | T106 |
| FR-019 | T133, T150, T327 | T106, T308 |
| FR-020 | T134, T325a, T330, T333, T335, T336 | T305a, T313, T315 |
| FR-021 | T152, T169, T172, T332 | T120, T128, T311 |
| FR-021a | T169, T201, T216, T331 | T185, T194, T240 |
| FR-022 | T148, T153, T328 | T101, T120, T308 |
| FR-023 | T140, T162, T173 | T121 |
| FR-024 | T136, T139, T162 | T109, T117, T121, T189 |
| FR-025 | T137, T139, T164, T165, T170, T175, T218, T221 | T110, T112, T123c, T127, T185, T189, T196d, T197 |
| FR-025a | T133, T139, T150, T164, T165, T170, T175, T218, T327 | T101, T103, T112, T112a, T114, T117, T120, T122, T123b, T127, T129, T189, T196c, T197, T198, T300, T308 |
| FR-026 | T133, T135, T138, T139, T151, T164, T165, T170, T175, T218, T221, T327 | T101, T108a, T111, T112, T120, T123c, T127, T129, T196d, T197, T300, T308 |
| FR-027 | T056, T142, T161, T168, T174 | T113 |
| FR-028 | T141, T158, T163 | T117, T122 |
| FR-029 | T141, T163, T203, T223 | T112, T122, T123b, T187 |
| FR-030 | T142, T170, T174, T247 | T113, T127, T129 |
| FR-031 | T141, T165, T174, T203, T223 | T112, T115, T123b, T129, T187 |
| FR-032 | T141, T163, T174 | T116, T129 |
| FR-033 | T143, T157, T165, T170, T174 | T114, T123c, T126, T131, T182 |
| FR-034 | T203, T216, T217, T222 | T187, T190, T196, T198, T225 |
| FR-035 | T203, T217, T223a | T186, T188a, T190, T196a, T225 |
| FR-036 | T201, T210 | T185, T191 |
| FR-037 | T201, T202, T209, T210, T211 | T185, T191 |
| FR-038 | T201, T211, T217 | T185, T196d |
| FR-039 | T213, T219, T221, T223 | T193, T196, T197, T198, T225 |
| FR-040 | T203, T218, T221, T222, T223 | T187, T196c, T196d, T197, T198, T199 |
| FR-040a | T203, T216, T218, T221, T223 | T189, T196, T198, T225 |
| FR-041 | T203, T218, T221, T222, T223a | T188, T188a, T196, T196a, T196c, T196d, T197, T198, T198a, T199, T225 |
| FR-042 | T201, T207, T212 | T185, T192 |
| FR-043 | T206 | T184, T192 |
| FR-044 | T007, T019, T052, T132, T200, T207, T208, T244, T258, T318, T346, T352 | T006, T192 |
| FR-045 | T202, T209, T259, T263 | T237, T276 |
| FR-046 | T257, T260, T345, T347 | T230, T237, T276, T357 |
| FR-047 | T257, T260, T345 | T237 |
| FR-048 | T203, T261 | T187, T237 |
| FR-049 | T245, T255, T268 | T228, T235, T236, T239, T276 |
| FR-050 | T248, T250, T268 | T228, T230 |
| FR-051 | T252, T268, T269, T270, T271, T272 | T232, T239, T241, T242, T243 |
| FR-052 | T248, T249, T268 | T227, T229, T272b, T273, T276 |
| FR-053 | T249, T258, T262, T271 | T233, T239, T241, T243 |
| FR-054 | T249 | T229 |
| FR-055 | T264, T269, T271, T272 | T238, T239, T243, T276 |
| FR-056 | T264, T265, T269, T271, T272 | T238, T243, T276 |
| FR-057 | T142, T252, T268, T272 | T113, T231, T242 |
| FR-058 | T060, T219, T253, T261, T265, T269, T289, T290, T295 | T024, T234, T278, T279, T287, T288, T297 |
| FR-059 | T069, T252, T269, T271, T272, T291, T293 | T232, T241, T242, T282 |
| FR-060 | T065, T066, T067, T068, T156, T157, T161, T167, T215, T267 | T033, T036, T124, T126, T281 |
| FR-061 | T057, T058, T074, T075, T077, T089, T098, T292, T294 | T025, T026, T037, T038, T048, T099, T280, T281, T286, T288, T297, T311, T312 |
| FR-062 | T166, T169, T175, T336 | T127, T130, T315, T316 |
| FR-063 | T145, T166, T170, T174 | T119, T131 |
| FR-064 | T145, T251, T263, T269 | T119, T233, T239 |
| FR-065 | T145, T353 | T119, T194, T240, T305 |
| NFR-001 | T011, T013, T080, T092 | T004, T047, T236, T344 |
| NFR-001a | T017, T062, T064, T078, T079, T080, T081, T082, T085, T086, T088, T097, T246 | T030, T032, T034, T042, T043, T044, T049, T051, T099 |
| NFR-002 | T352 | T344 |
| NFR-003 | T013, T080 | T047, T344 |
| NFR-004 | T291, T292, T295 | T282, T283, T284, T287, T297 |
| NFR-005 | T075, T090, T094, T351 | T039, T041, T124, T355 |
| NFR-006 | T071, T072, T073, T088, T353 | T031, T034, T046, T099 |
| NFR-007 | T055, T072, T087, T091, T322, T353 | T031, T035, T046, T104, T105, T184, T304 |
| NFR-008 | T326 | T309, T339 |
| NFR-009 | T324, T332, T334 | T299, T306, T311 |
| NFR-010 | T014, T095, T148, T158, T348 | T005, T117, T185, T342 |
| NFR-011 | T061, T064, T083, T084, T088, T096 | T029, T044, T045, T050, T099, T182 |
| SC-001 | — | T102, T275, T337, T343, T357, T359 |
| SC-002 | — | T301a, T337, T340, T343, T359 |
| SC-003 | T350 | T103a, T109, T110, T112, T123c, T177, T196d, T354, T359 |
| SC-004 | T350 | T103a, T181, T182, T356, T359 |
| SC-004a | T350 | T103a, T177, T178, T354, T359 |
| SC-005 | — | T339, T340, T359 |
| SC-006 | — | T102a, T179, T182, T359 |
| SC-007 | — | T300, T308, T340, T359 |
| SC-008 | — | T300, T307, T340, T359 |
| SC-009 | — | T301, T305, T306, T340, T359 |
| SC-010 | T325b, T331, T335a | T101, T104, T302, T303, T304, T305a, T312, T314a, T317, T340, T359 |
| SC-011 | T266 | T238, T275, T276, T359 |
| SC-012 | T247 | T275, T359 |
| SC-013 | T246 | T227, T229, T272a, T272b, T273, T273a, T276, T359 |
| SC-014 | T250 | T230, T275, T276, T359 |
| SC-015 | T351 | T279, T296, T297, T359 |
| SC-016 | — | T280, T281, T297, T311, T359 |
| SC-017 | T348, T349 | T342, T358, T359 |
| SC-018 | T351 | T102, T180, T182, T301a, T338, T359 |
| SC-019 | T351 | T224, T225, T359 |
| SC-020 | T351 | T274, T359 |
| SC-021 | T351 | T274, T359 |
| SC-022 | — | T240, T276, T359 |

---

## Resolved issues

The owner decided the issues found when this file was generated on **2026-12-15**. The decisions are
recorded in [plan.md § Decisions on task open issues (2026-12-15)](plan.md#decisions-on-task-open-issues-2026-12-15)
and applied to the design documents. New tasks have letter-suffixed IDs, so existing IDs are
unchanged. None of the decisions changes the spec or the constitution.

| # | Issue | Decision | Tasks added / changed |
|---|---|---|---|
| A1 | **When a URL project is created.** The old contract returned a project before the URL checks finished, but a rejected URL must create no project (US5 scenarios 5 and 9; SC-010). | A URL submission creates an **intake**: it is not a project and is not listed. All checks run as the `intake_url` job (light lane). The Project, Source and Article are created in one transaction only when every check passes. On rejection the intake and its fetched blobs are deleted, and the specific error is shown through the job and the `intake.rejected` event. The full-text PDF choice (FR-016) is made while the intake waits in `needs_choice`. Re-fetch runs through the same intake. See [data-model.md § Intake](data-model.md#intake-url-submission-decision-a1) and [http-api.md § URL intake](contracts/http-api.md#url-intake-decision-a1). | Added: T305a, T314a, T325a, T325b, T335a. Changed: T310, T312, T313, T315, T316, T317, T331, T333, T334, T335, T336, T338, T343 |
| A2 | **Listening to audio before rendering (FR-051).** | **Generate audio** is a separate, user-started heavy step that ends at the `audio_ready` stage. The user plays the scene audio. **Render preview** is another separate step and is refused with `409 audio_required` until audio exists for every scene. SC-020 is measured with the two steps started back to back. | Changed: T232, T239, T241, T242, T243, T252, T253, T268, T269, T270, T271, T272, T274, T279, T288, T296, T343 |
| A3 | **"Keep and adjust" the storyboard after a script edit.** | New storyboard edit operation `relink_script`: it points the storyboard to the newly approved script version and re-runs the partition check. Mismatched scenes get `narration_mismatch` and uncovered sentences get `unassigned_sentence`; both block approval until fixed. Regenerating the storyboard remains the other option. | Added: T188a, T196a, T198a, T223a. Changed: T188, T197, T203, T218, T221 |
| A4 | **Confirming cancellation of a running job.** | A script or storyboard `PATCH` that would cancel a running dependent job returns `409 running_job_conflict` naming the job; the client repeats it with `?confirm=true`. Queued dependents are cancelled without confirmation and listed in `cancelled_jobs[]`. Implemented in Phase 2 (script) and Phase 3 (storyboard), with a shared confirmation dialog. | Added: T123a, T165a, T173a, T196b. Changed: T027, T127, T129, T170, T174, T197, T218, T221, T222, T269, T285, T293, T295 |
| A5 | Voice alignment patch and wpm calibration need the Piper sidecar (Phase 4). | Accepted as proposed: both are done in Phase 4; Phases 2–3 estimate at 150 wpm. | No change (T113, T246, T247 as generated) |
| A6 | Quickstart Foundational check 4 mentions upload, which arrives in Phase 2. | Accepted as proposed: Phase 1 checks light-lane availability only; upload is re-checked at the Phase 2 checkpoint. | No change (T099, T182) |
| A7 | SC-003, SC-004 and SC-004a need HTML articles, which arrive in Phase 6. | Accepted as proposed: Phase 2 measures the PDF half; the full set is measured in Polish. | No change (T177, T181, T350, T354, T356) |
| A8 | **Corpus licensing.** | Only articles under CC-BY or a more permissive license are committed, each recorded in a manifest with source URL, license, retrieval date and attribution. Other articles are fetched by a download script into a git-ignored folder. Location: see the corpus row in the table below. | Added: T101a, T101b. Changed: T102, T179, T337, T338, T350 |
| A9 | **No independent forced aligner for SC-013.** | No aligner dependency. A golden set of 3 scenes with hand-annotated word onsets is checked without the `gpu` marker; the annotation protocol is documented in `backend/tests/eval/`. A `gpu` drift check re-synthesizes the scenes so that a voice or Piper change triggers re-annotation. | Added: T272a, T272b, T273a. Changed: T273, T276 |
| A10 | **Citation check basis (FR-026).** | New field `Article.references` (a reference list detected from the article's own reference section) and new blocker kind `unsupported_citation`. Citation patterns are checked against it; with no reference list, every citation pattern is flagged. | Added: T108a. Changed: T101, T111, T112, T120, T127, T129, T133, T135, T138, T139, T151, T164, T300, T308, T327 |
| A11 | **Formulas that cannot be read reliably.** | Blocks containing formulas are marked (`ContentBlock.has_formula`). Statements that cite them are rated `unclear` automatically, without calling the model. Follow-up (2026-12-15): such a flag **cannot be accepted** (`409 formula_statement_not_acceptable`). It clears once no referenced block has `has_formula`: the user re-sources the statement, sets it to connective, or removes it; a text-only edit keeps the flag (clarified after the final analysis). Detection thresholds: math fonts, or ≥ 15 % mathematical characters with at least 3 of them; HTML signals as in research R11; starting values that tests may recalibrate. | Added: T112a; follow-up: T123b, T196c. Changed: T101, T120, T129, T133, T139, T150, T164, T300, T308, T327; follow-up: T112a, T127, T129, T139, T150, T164, T165, T170, T175, T197, T198, T218, T221; clarification: T112a, T123b, T196c |
| N1 | **Number and citation flags cannot be accepted** (owner decision after the final analysis, 2026-12-15). | SC-003 requires 0 unmatched numbers in approved scripts and diagrams, and FR-026 forbids citations to works the article does not cite. Accepting `number_unmatched` or `unsupported_citation` is refused with `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable`; the UI shows no accept option and explains the fix. A number flag clears when the number is corrected, the statement is re-sourced to a passage containing it, or the statement is removed; a citation flag clears when the citation or the statement is removed. | Added: T123c, T196d. Changed: T110, T111, T112, T127, T129, T139, T165, T170, T175, T197, T198, T218, T221 |
| A12 | **No tool for generating TypeScript types.** | openapi-typescript 7.13.0, dev-only, MIT (checked 2026-12-15 and recorded in `THIRD_PARTY_LICENSES.md`). | Changed: T052, T093 |
| A13 | **SC-006 does not need a GPU.** | The SC-006 evaluation has no `gpu` marker. Follow-up decision (2026-12-15): a third marker, `eval`, groups slow tests that need no GPU; SC-006 (T179) and, by a later owner decision the same day, the SC-022 no-figures video test (T240) are marked `eval`, excluded from the default run (`pytest -m "not eval and not gpu"`) and run at every checkpoint by `scripts/check.sh --eval`, on any machine. Markers are strict. | Changed: T179; follow-up: Format section, T004, T008, T011, T020, checkpoints T021, T099, T182, T225, T276, T297, T340, T359, and "Within each phase"; T240 marked `eval`; T239 and T280 to be timed when written and moved only with the owner's approval |
| A15 | No port for model downloads. | Accepted as proposed: a `ModelSourcePort`, recorded in `contracts/ports.md`. | No change (T064, T082) |

### Accepted layout and format choices (former section B)

The owner accepted all of these on 2026-12-15. They are file locations and formats, not behaviour.

| Choice | Reason |
|---|---|
| `scripts/check.sh` and `scripts/check_licenses.py` at the repository root | The plan calls for a "CI-equivalent local script" without a path |
| `backend/models.lock` in TOML (read with the standard library's `tomllib`) | The plan does not specify a format |
| Fakes in `backend/src/rwb/adapters/fakes/` | The e2e tests run the real backend with fake adapters, so the fakes must be importable at run time |
| Shared language-detection and sentence helpers in `backend/src/rwb/adapters/extract_common/` | Used by both PDF and HTML extraction; not in the plan tree |
| Routers in `backend/src/rwb/api/routers/` | The plan names only `api/` |
| Query-parameter frontend routes (`/project/script?id=…`) | A Next.js static export cannot pre-render dynamic `[id]` routes for projects created at run time |
| `tts-sidecar/tests/` for the sidecar tests | The plan tree lists only `src/` |
| Golden images under `backend/tests/fixtures/golden/`; manual protocols and reports under `backend/tests/eval/` | The plan gives no location |
| Test corpus in `backend/tests/fixtures/corpus/`: `MANIFEST.toml` (one entry per article: source URL, license, retrieval date, attribution, sha256, `committed`), openly licensed files in `open/`, `download.py` for the rest, and the git-ignored `external/` folder (decision A8) | The decision asks for the manifest location to be recorded here |
| SC-013 golden set in `backend/tests/fixtures/eval/sc013_golden/` and its protocol in `backend/tests/eval/sc013_annotation_protocol.md` (decision A9) | The plan gives no location |
| SC-006 test set in `backend/tests/fixtures/corpus/open/sc006/` with correct answers in `backend/tests/fixtures/eval/sc006_truth.toml`; evaluation-set PDFs in `corpus/open/eval/`; benchmark HTML article in `corpus/open/benchmark-article/` | The plan gives no location |
| Constitution housekeeping (removing the Sync Impact Report comment) is **not** a task | It would change the constitution; the plan leaves it to a separate commit by the owner |

## Open issues

Every FR, NFR and SC in spec.md has at least one implementing task and at least one test,
evaluation or checkpoint task (see the coverage table). Only these owner actions remain open. Neither
blocks a phase.

| # | Issue | Where it comes from | Affected tasks |
|---|---|---|---|
| A14 | **Plan open decisions (non-blocking):** the project's own license and the real hand asset. Phases 4–6 use the placeholder hand (T257). The real asset (T345) must come from the owner before the Polish checkpoint. T352 records the project license only if it has been decided. | plan Open decisions | T257, T345, T346, T352 |
| A16 | **People needed:** SC-004 needs a subject-matter reviewer, and SC-017 needs a first-time user for a moderated session. If they are not available at a checkpoint, the protocol is still written, the report lists the criterion as pending, and the owner decides whether to merge. | spec SC-004, SC-017 | T181, T182, T356, T358 |
