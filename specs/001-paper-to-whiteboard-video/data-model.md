# Data Model: Article to Whiteboard Video (MVP)

**Feature**: `specs/001-paper-to-whiteboard-video` | **Date**: 2026-12-14 | **Plan**: [plan.md](plan.md)

All domain types are typed models in the domain layer (`backend/src/rwb/domain/`), with no imports
from the API, UI, database or rendering code (Principle IV). The SQLite schema stores them; large
or derived content lives in the content-addressed blob store (research R9).

Conventions:

- IDs are UUIDv7 strings (sortable). `*_hash` fields are lowercase hex sha256.
- **Versioned artifacts are immutable.** An edit creates a new version row; a project points to its
  current version. Approvals point at an exact version and its content hash.
- Timestamps are UTC ISO-8601.
- JSON columns hold domain models serialized canonically (sorted keys, no insignificant whitespace),
  so the same content always has the same hash.

---

## Entity overview

```text
Intake (URL, transient) ──> Project (created only when every check passes)
Project 1─* Source(version) 1─1 Article
Project 1─* Analysis(version) ──> Article
Project 1─* Script(version)   ──> Analysis          Script 1─* Section 1─* Sentence *─* FactRef
Project 1─* Storyboard(version) ──> Script(approved version)
                                     Storyboard 1─* Scene 1─* VisualElement
Project 1─* Approval ──> Script|Storyboard (version + content_hash)
Project 1─* Render ──> Storyboard(approved version)  Render *─* CacheEntry(segments)
Job *─1 Project (null for setup and system-check jobs, and for new-URL intake jobs)            Job 1─* JobUnit ──> CacheEntry
CacheEntry ──> Blob                                   ModelInstall (global)
```

---

## Project

| Field | Type | Rules |
|---|---|---|
| id | UUID | |
| title | str | From article title; user-editable display name |
| target_length_s | int | 30–300, default 60 (FR-027) |
| current_source_id / analysis_id / script_id / storyboard_id | UUID? | Point to current versions |
| stage | enum | see state machine below |
| created_at, updated_at | timestamp | |
| deleted_at | timestamp? | Soft delete, then blob garbage collection (FR-001) |

**Stage state machine** (FR-002). Derived from artifact states, stored for fast listing:

```text
input → extracted → analyzed → script_draft ⇄ script_approved → storyboard_draft ⇄ storyboard_approved
      → audio_ready (scene audio, cues and timing plans; the user can listen) → previewed → exported
```

`audio_ready` is reached by the separate **Generate audio** step. Rendering a preview or the final
video is a separate step that requires it (decision A2; FR-051).

Any edit moves the stage back to the matching `*_draft` (FR-004). A script edit also moves an
existing storyboard to `storyboard_draft`.

---

## Source

| Field | Type | Rules |
|---|---|---|
| id, project_id | UUID | |
| version | int | Starts at 1; +1 on each user-requested re-fetch (FR-020) |
| origin | enum `upload` \| `url` | |
| requested_url, final_url | str? | `url` origin only; final after ≤ 5 redirects |
| retrieved_at | timestamp | |
| format | enum `pdf` \| `html` | Decided from bytes (FR-008) |
| original_blob_hash | hash | The PDF or the HTML as fetched; stays local (FR-065) |
| robots_outcome | enum `allowed` \| `absent_restricted` \| `not_applicable` | `not_applicable` for uploads. Disallowed or unreadable never produce a Source (fetch is refused) |
| robots_checked_at | timestamp? | |
| access_check | enum `public` | Non-public sources are rejected before a Source exists |
| full_text_pdf_offer | str? | `citation_pdf_url` or labelled link found (FR-016) |
| multipage_warning | bool | FR edge case "article continues on other pages" |
| content_hash | hash | Hash of the resulting Article (detects "same content" re-fetches) |

Rejected inputs are not stored as Sources. They are reported with an error code (see
[contracts/http-api.md](contracts/http-api.md#errors)) and logged. A URL Source is created only by
a successful [Intake](#intake-url-submission-decision-a1).

---

## Intake (URL submission, decision A1)

A submitted URL first becomes an **Intake**, not a Project. It never appears in the project list.
Every check runs inside the intake job (`intake_url`, light lane), and the Project, Source and
Article are created together, in one transaction, only when all checks pass (User Story 5
scenarios 5 and 9; SC-010).

| Field | Type | Rules |
|---|---|---|
| id | UUID | |
| requested_url | str | Validated before the intake is created (scheme, credentials, IP literal) |
| state | enum | below |
| job_id | UUID | The current `intake_url` job. Replaced when the user's choice starts a new job (see below) |
| full_text_pdf_offer | str? | Set when the page declares a full-text PDF (FR-016) |
| choice | enum `page` \| `pdf`? | The user's answer to the offer |
| refetch_project_id | UUID? | Set when the intake is a user-requested re-fetch of an existing project (FR-020) |
| created_at | timestamp | |

**Lifecycle**:

```text
created ──► fetching ──► checking ──► accepted ──► (deleted; project exists)
                             │  ▲
                             │  └── needs_choice ── user picks page|pdf ──► fetching (PDF) / checking
                             ▼
                          rejected ──► (deleted)
```

- **Checks, in order**: URL validation, SSRF/address checks, robots.txt, access (sign-in, paywall),
  size, content type from bytes, extraction, language, meaningful article.
- **Waiting for a choice** (FR-016): when the page declares a full-text PDF, the job sets
  `needs_choice`, keeps the fetched page, sends the event `intake.needs_choice` and **completes**, so
  no job waits on the user. The choice enqueues a new `intake_url` job, and `job_id` points to it.
  The intake stays in `needs_choice` until the user chooses or deletes it.
- **Rejected**: the intake record and every blob it fetched are deleted. The error code and message
  stay on the finished job (`Job.error_code`, `Job.error_message`), so the user still sees the
  specific error. No project is created.
- **Accepted**: the Project, Source (with `robots_outcome`, `final_url`, `retrieved_at`) and Article
  are created and the intake is deleted in the same transaction. The job records the new
  `project_id`.
- **Re-fetch** (FR-020): the same pipeline with `refetch_project_id` set. On success it adds a new
  Source version and revokes every approval (`source_refetched`). On rejection the project is left
  unchanged and the error is shown.
- **Interrupted** intake jobs follow the normal resume rules (FR-061).

---

## Article (common form, FR-018)

Stored as one canonical JSON document per Source.

| Field | Type | Rules |
|---|---|---|
| id, source_id | UUID | |
| schema_version | int | |
| metadata | `ArticleMetadata` | title, authors[], publication_date?, publisher_or_site?, each with `found: bool` (FR-014) |
| language | str | Must be `en` to proceed (FR-022) |
| article_text | str | Canonical text: blocks joined with `\n\n`; all offsets refer to it |
| sections | list[`Section`] | In order |
| blocks | list[`ContentBlock`] | In order |
| figures, tables | list[`Figure`], list[`Table`] | |
| standard_sections | map `abstract\|introduction\|methodology\|results\|conclusion` → section_id? | null = "not found" (FR-015) |
| references | `ReferenceList?` | The article's own reference or bibliography section, when detected (decision A10; FR-026) |
| meaningful_check | `{passed, word_count, prose_paragraphs, link_density, reason?}` | FR-017 |
| extraction_warnings | list[str codes] | e.g. figures not extracted (FR-021) |

**Section**: `id`, `heading` (as written in the article; the article title when it has no headings),
`level`, `standard_type?`, `block_ids[]`.

**ContentBlock**: `id` (stable within the Article), `kind` (`heading` \| `paragraph` \| `list_item` \|
`caption` \| `table_cell`), `text`, `char_start`, `char_end` (into `article_text`), `section_id`,
`location: SourceLocation`, `has_formula: bool`.

`has_formula` (decision A11) is set during extraction when a block contains a formula or
mathematical notation. Detection uses generic signals only:
- **PDF**: any text run in a math font, or mathematical characters making up at least 15 % of the
  block's non-space characters with at least 3 of them (thresholds in research R11). These are
  starting values; the extraction tests may recalibrate them, and research R11 records any change.
- **HTML**: MathML, TeX delimiters, and image-only equations with TeX `alt` text.

Factual statements citing such a block are rated `unclear` automatically, and the flag **cannot be
accepted** (see StatementChecks).

**ReferenceList** (decision A10): `section_id` (the section whose heading is classified as
references, bibliography, works cited or literature cited), `entries[] {text, char_start,
char_end}`. Null when the article has no detectable reference section.

**SourceLocation** (FR-019; constitution III), a tagged union:

- `PdfLocation { page: int (1-based) }`
- `HtmlLocation { url: final_url, section_heading: str, char_offset: int }`

**Figure**: `id`, `caption?`, `location`, `image_blob_hash?` (reference only, never rendered into
video: FR-021a, SC-022), `extracted: bool`, `failure_reason?`.
**Table**: `id`, `caption?`, `location`, `cells[][]` (text), `extracted: bool`.

Validation: block offsets are contiguous and non-overlapping; every block belongs to exactly one
section; `article_text[char_start:char_end] == text`.

---

## Fact and SourceReference

**Fact** (created only by the fact-extraction step, research R12):

| Field | Type | Rules |
|---|---|---|
| id | str (`F` + number, unique per Analysis) | |
| category | enum `problem` \| `method` \| `contribution` \| `finding` \| `limitation` \| `other` | |
| statement | str | Model's paraphrase; never shown as a quote |
| reference | `SourceReference` | |

**SourceReference** (constitution III minimum content):

| Field | Type | Rules |
|---|---|---|
| block_id | str | Must exist in the Article |
| quote | str | Verbatim; verified by normalized exact match (FR-024) |
| char_start, char_end | int | Exact match position in `article_text` |
| location | `SourceLocation` | Copied from the block; HTML adds `char_offset = char_start` |
| verified | bool | Facts with `verified = false` are discarded before storage |

---

## Analysis (versioned)

| Field | Type | Rules |
|---|---|---|
| id, project_id, article_id | UUID | |
| version | int | |
| facts | list[`Fact`] | Verified facts only |
| problem, method, contributions[], key_findings[], limitations[] | list[`AnalysisItem`] or `NotStated` | FR-023: `NotStated` renders "not stated in the article" |
| model_fingerprint | str | model digest + prompt version |

**AnalysisItem**: `text`, `fact_ids[]` (≥ 1), `checks: StatementChecks`.

**StatementChecks** (shared by analysis items, script sentences and scene narration):

| Field | Type | Rules |
|---|---|---|
| numbers | `{status: ok \| flagged, unmatched: [str]}` | FR-025, SC-003. A flag (blocker `number_unmatched`) **cannot be accepted** (decision N1). It clears only when the number is corrected to match the referenced passage, the statement is re-sourced to a passage containing the number, or the statement is removed |
| citations | `{status: ok \| flagged, unmatched: [str]}` | FR-026, decision A10: a citation pattern (author-year, `[n]`, DOI) in the statement that does not match an entry of `Article.references` is flagged; any citation pattern is flagged when `references` is null. A flag (blocker `unsupported_citation`) **cannot be accepted** (decision N1). It clears only when the citation is removed from the statement, or the statement is removed |
| meaning | `{rating: supported \| not_supported \| unclear, reason, checked_hash, acceptable: bool}` | FR-025a; `checked_hash` = hash(text + quotes + model fingerprint). If any referenced block has `has_formula = true`, the rating is `unclear` with the fixed reason "the source passage contains a formula that cannot be checked reliably", and the model is not asked (decision A11). Such a flag has `acceptable = false`: it **cannot be accepted** (spec edge case: unreliable formulas are not narrated as facts). It clears once no block referenced by the statement's `fact_ids` has `has_formula`: by re-sourcing the statement to blocks without a formula, by setting its kind to `connective` (the formula rule and the meaning check apply only to `factual` statements), or by removing it. "Editing" the statement means editing its text **and** its references; a text-only edit keeps the flag. Every other meaning flag has `acceptable = true` |
| acceptance | `{accepted_at, approval_id?, covers: list[meaning \| unsourced]}`? | User's explicit acceptance of a flagged item; recorded with the approval (FR-025a). It covers only the acceptable flags: a `meaning` flag with `acceptable = true`, and the unsourced label of a user-written factual statement (FR-031). It never clears a `numbers` or `citations` flag (decision N1). An accept request for a statement with no acceptable flag is refused with the code of its flag: `409 formula_statement_not_acceptable`, `409 number_unmatched_not_acceptable` or `409 unsupported_citation_not_acceptable`, checked in that order |

A statement **blocks approval** if any of these holds:

- `numbers.status = flagged` (never acceptable; decision N1);
- `citations.status = flagged` (never acceptable; decision N1);
- `meaning.rating ≠ supported` and `acceptance` does not cover `meaning` (impossible while
  `meaning.acceptable = false`);
- it is user-marked factual with no fact reference and `acceptance` does not cover `unsourced`.

Number, citation and formula flags therefore block approval until the statement is fixed as
described above or removed.

---

## Script (versioned)

| Field | Type | Rules |
|---|---|---|
| id, project_id | UUID | |
| version, parent_version | int | |
| analysis_id | UUID | |
| target_length_s | int | Copied from project at generation |
| sections | list[`ScriptSection`] | Ordered, named (FR-028) |
| estimated_duration_s | float | Σ sentences at the voice's calibrated words-per-minute (research R4) |
| content_hash | hash | |
| status | enum `draft` \| `approved` \| `superseded` | |

**ScriptSection**: `id` (stable across versions), `name`, `sentences[]`, `estimated_duration_s`.

**Sentence**:

| Field | Type | Rules |
|---|---|---|
| id | str | Stable across versions unless the sentence is replaced |
| text | str | English |
| kind | enum `factual` \| `connective` | Connective sentences need no reference (FR-029) |
| fact_ids | list[str] | Required for `factual` generated sentences |
| origin | enum `generated` \| `regenerated` \| `user_written` | FR-031 |
| checks | `StatementChecks` | |

**Approval rules** (FR-030, FR-033, User Story 1): blocked if `estimated_duration_s > target × 1.10`,
or `> 300 − overhead` (overhead = attribution card + lead/tail pauses, computed by the timing rules),
or any sentence blocks approval.

---

## Storyboard (versioned)

| Field | Type | Rules |
|---|---|---|
| id, project_id | UUID | |
| version | int | |
| script_id | UUID | Must reference an **approved** script version (FR-003); changed only by generation or by the `relink_script` operation |
| scenes | list[`Scene`] | Ordered |
| estimated_duration_s | float | |
| content_hash | hash | |
| status | enum `draft` \| `approved` \| `superseded` | |

**Scene**:

| Field | Type | Rules |
|---|---|---|
| id | str | Stable across versions |
| order | int | |
| narration | list[`SceneSentence`] | See SceneSentence below; user-written and regenerated items follow the FR-040/FR-040a rules |
| visual_elements | list[`VisualElement`] | ≥ 1 for approval; see [contracts/visual-spec.md](contracts/visual-spec.md) |
| drawing_order | list[element_id] | A permutation of the elements |
| animation | list[`AnimationInstruction`] | e.g. `draw(element)`, `write(label)`, `arrow(a,b)`, `highlight(element)`, `pause(s)`, each optionally bound to a narration sentence |
| transition_out | enum `cut` \| `fade` \| `board_wipe` | FR-048 |
| estimated_duration_s | float | |
| revision | int | +1 on any change; feeds cache keys |

**SceneSentence** (one narration item; FR-040 applies the script's sourcing and labelling rules):

| Field | Type | Rules |
|---|---|---|
| id | str | Stable within the scene; the `item_id` of the storyboard narration operations |
| script_sentence_id | str? | Set for items taken from the script. Kept when the item is edited in the storyboard; the partition rule compares these ids |
| text | str | English |
| kind | enum `factual` \| `connective` | Copied from the script sentence for items taken from the script; changed with `set_narration_kind`. Connective items need no reference (FR-029) |
| fact_ids | list[str] | Required for `factual` items (FR-029, FR-040); copied from the script sentence for items taken from the script; changed with `relink_narration`. The formula rule and the meaning check read these ids |
| origin | enum `generated` \| `regenerated` \| `user_written` | Items taken from the script copy the script sentence's origin; any storyboard edit of the item sets `user_written` (FR-031, FR-040); scene regeneration sets `regenerated` (FR-040a) |
| checks | `StatementChecks` | Same checks and blocking rule as script sentences (FR-024, FR-025, FR-025a, FR-026, FR-040) |

**Partition rule** (FR-035): concatenating the `script_sentence_id`s of all scenes' `narration`,
restricted to items that have one, must equal the approved script's sentence ids exactly, in
order, with no gaps or duplicates. The rule compares ids, not text: an item edited in the
storyboard keeps its `script_sentence_id` and gets `origin = user_written`, and still satisfies
the rule. User-added or regenerated narration is allowed in addition, and is checked
(FR-040, FR-040a).

**Relink after a script edit** (decision A3; edge case "keep and adjust"). After an approved
script is edited, both approvals are revoked. Once the new script version is approved, the user
either regenerates the storyboard or applies the `relink_script` operation. Relinking:

- creates a new storyboard version with `script_id` set to the newly approved script version, and
  keeps every scene and every manual edit;
- re-runs the partition rule against the new version;
- flags each narration item whose script sentence was removed from the script, or whose script
  sentence's text changed between the old and the new script version (blocker
  `narration_mismatch`). Text the user edited in the storyboard is not a mismatch by itself;
- flags each new-version sentence that is in no scene (blocker `unassigned_sentence`, naming the
  neighbouring scenes);
- requires a valid approval of the new script version (`require_approved_script()`).

Storyboard approval stays blocked until every mismatch is fixed by editing scene narration: an
item whose script sentence changed is cleared by editing it (it keeps its `script_sentence_id`);
an item whose script sentence was removed is removed, or kept as user-added narration without a
`script_sentence_id`.

**Approval rules** (FR-041): ≥ 1 scene; every scene has narration and ≥ 1 visual element; every
diagram/chart label or value that carries a number has a valid fact reference (`unsourced_value`)
and the number is in that fact's passage (`number_unmatched`; neither can be accepted, decision N1;
FR-025, FR-038);
the partition rule holds against `script_id` (no `narration_mismatch` or `unassigned_sentence`);
no unaccepted blocking statement; total estimate ≤ 300 s − overhead.

---

## Approval

| Field | Type | Rules |
|---|---|---|
| id, project_id | UUID | |
| artifact_kind | enum `script` \| `storyboard` | |
| artifact_id, artifact_version | UUID, int | |
| content_hash | hash | Must equal the artifact's current hash to be valid |
| approved_at | timestamp | FR-033 |
| accepted_flags | list[{statement_ref, check: meaning \| unsourced, reason}] | FR-025a, FR-031; number and citation flags are never accepted (decision N1) |
| revoked_at, revoked_reason | timestamp?, enum `edited` \| `script_changed` \| `source_refetched` | FR-004, FR-020 |

**Validity**: an approval is valid only if not revoked **and** `content_hash` matches the
artifact's current hash. The gate functions `require_approved_script()` and
`require_approved_storyboard()` live in the domain layer and are called by every use case that
starts storyboard generation, media generation or rendering (FR-003: "regardless of how the step
is triggered").

---

## Job and JobUnit (research R8)

**Job**

| Field | Type | Rules |
|---|---|---|
| id | UUID | |
| project_id | UUID? | null for model setup, system checks and URL intake jobs. An accepted intake's job records the new project; a re-fetch intake's job carries the project being re-fetched |
| kind | enum | `extract`, `intake_url`, `fetch_figures`, `analyze`, `generate_script`, `regenerate_section`, `meaning_check`, `generate_storyboard`, `regenerate_scene`, `scene_still`, `generate_media`, `render_preview`, `render_final`, `model_setup`, `system_check` |
| lane | enum `heavy` \| `light` | Heavy = LLM, speech, video render (FR-005a) |
| state | enum | below |
| queue_seq | int | Monotonic; FIFO order |
| inputs | list[{kind, id, version, hash}] | Dependency invalidation. An edit to an input cancels queued dependents with a message. If a **running** job depends on it, the edit is refused with `409 running_job_conflict` naming the job, and applied only when repeated with `confirm=true`, which cancels the job first (decision A4) |
| params | JSON | e.g. section id, instruction, resolution |
| progress | {units_done, units_total, current, eta_s?} | |
| error_code, error_message | str? | Path-free (NFR-007) |
| cancel_requested | bool | |
| created_at, started_at, finished_at | timestamps | |

**Job state machine**:

```text
             enqueue                 worker picks (lane slot free)
   (new) ───────────► queued ─────────────────────────────► running ──► completed
                        │  ▲                                   │  │
          app restart   │  │ user resumes                      │  └──► failed (error_code)
                        ▼  │                                   │
                       held ──── user declines ──► cancelled ◄─┤ cancel / input edited
                                                     ▲         │
   app restart while running ──► interrupted ───────┘         │
                                     │  user resumes (placed ahead of held jobs)
                                     └──────────────► queued ──┘
```

**JobUnit**: `job_id`, `unit_key` (e.g. `scene:<id>:audio`), `state` (`pending` \| `done`),
`output_cache_key?`, `finished_at?`. On resume, `done` units whose cache entry still exists are
skipped (FR-061, SC-016).

---

## CacheEntry and Blob (research R9)

**Blob**: `hash` (PK), `size`, `media_type`, `created_at`, path derived from hash. Never mutated.

**CacheEntry**: `cache_key` (PK), `kind`, `blob_hash?`, `meta` (JSON, e.g. duration, word timings),
`engine_versions` (JSON), `created_at`, `last_used_at`.

Per-scene key chain: see research R9. The keys are pure functions in the domain layer
(`domain/caching.py`), so they are unit-testable and do not depend on storage.

---

## Media artifacts (stored as CacheEntries)

- **SceneAudio**: WAV blob (22,050 Hz mono), `duration_s`, `sentence_spans[]` (start/end per
  sentence), `word_timings[]` (word, start, end), `alignment_source` (`piper` \| `fallback`).
- **SubtitleCues** (per scene, local times): `cues[] {start, end, lines[≤2], text}`, each line ≤ 42
  chars, duration ≥ 1 s (FR-054).
- **TimingPlan** (per scene): total duration (whole frames), lead-in, tail, element start/end times,
  drawing speed per element, `density_warning?` (edge case: too many elements for the narration).
- **VideoSegment**: H.264 video-only blob, resolution, frame count, burned-in cues.
- **ExportBundle**: final MP4 blob, SRT blob (global times), attribution text.

---

## Render

| Field | Type | Rules |
|---|---|---|
| id, project_id | UUID | |
| kind | enum `preview` \| `final` | 960×540 or 1920×1080, both 30 fps |
| storyboard_id, approval_id | UUID | Approval must be valid when the job starts **and** when it completes. Scene audio for that storyboard version must exist (`audio_ready`), else `409 audio_required` (decision A2) |
| segment_keys | list[cache_key] | In scene order plus attribution |
| state | enum `pending` \| `rendering` \| `complete` \| `failed` \| `cancelled` | Only `complete` renders are offered for playback/download (FR-059) |
| output_blob_hash, srt_blob_hash | hash? | |
| duration_s | float | Must be ≤ 300 (FR-057) |
| verified | `{width, height, fps, vcodec, acodec, duration}` | From ffprobe after encoding (SC-011) |

---

## ModelInstall (global; NFR-001a)

| Field | Type | Rules |
|---|---|---|
| model_id | str | e.g. `llm:qwen3:8b-q4_K_M`, `voice:en_US-ljspeech-high` |
| source | str | Fixed source from `models.lock` |
| expected_digest / expected_sha256 | str | From `models.lock` |
| license, size_bytes | str, int | Shown before consent |
| consent_at | timestamp? | Nothing downloads before this is set |
| state | enum `not_installed` \| `consented` \| `downloading` \| `verifying` \| `installed` \| `failed` | |
| bytes_done | int | Resume point |
| verified_at | timestamp? | |

`models.lock` (in the repository, versioned with the code) is the single source of fixed sources,
digests, checksums, sizes and licenses.

---

## SystemCheck

`checked_at`, `ram_gb`, `disk_free_gb`, `gpu {vendor, name, vram_total_gb, driver}?`,
`ollama {version, reachable}`, `ffmpeg {version, has_libx264}`, `piper_sidecar {version}`,
`load_probe {size, size_vram, fully_on_gpu}`, `unavailable_steps[]` (NFR-011).
