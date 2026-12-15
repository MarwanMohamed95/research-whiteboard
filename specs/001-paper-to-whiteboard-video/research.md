# Research: Article to Whiteboard Video (MVP)

**Feature**: `specs/001-paper-to-whiteboard-video` | **Date**: 2026-12-14 | **Plan**: [plan.md](plan.md)

Each section records a decision, why it was made, and what else was considered. "Verified" means
the fact was checked against the primary source during planning (2026-12-14); "confirm at adoption"
means it must be re-checked by the Setup task that adds the dependency (Principle II: documented
before adoption). The full license table lives in [THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md).

---

## R1. Licensing posture and per-component licenses (question 1)

**Decision**

- The product's own code is kept license-neutral: every library loaded **in-process** must be
  permissive (MIT, BSD, Apache-2.0, ISC, PSF, HPND, MPL-2.0 for test-only tools). Copyleft
  components (Piper/espeak-ng, FFmpeg built with libx264) run **only as separate executables**
  that the product talks to over pipes or the command line.
- The project's own distribution license is **not yet decided**. Recommendation: Apache-2.0 for
  the product, GPL-3.0-or-later for the small Piper sidecar (see R4). This is an open decision for
  the project owner; the design above keeps both options open.

| Component | Version chosen | License | Status | How used |
|---|---|---|---|---|
| Piper TTS (OHF-Voice/piper1-gpl) | v1.9.1 (latest, released 11 Dec) | GPL-3.0 (repo declares GPL-3.0; COPYING file) | Verified | Separate sidecar process (R4) |
| Original rhasspy/piper | 2023.11.14-2 | MIT, archived Oct 2025, unmaintained | Verified | Rejected: unmaintained, no alignments |
| espeak-ng (bundled inside Piper) | as bundled | GPL-3.0-or-later | Confirm at adoption | Inside the sidecar only |
| Piper voice `en_US-ljspeech-high` | piper-voices, pinned revision | Dataset: LJ Speech, public domain; repo metadata: MIT | Verified (MODEL_CARD) | Downloaded at model setup |
| Piper voice `en_US-lessac-*` | — | Blizzard 2013 research licence: no commercial use, no redistribution | Verified | **Rejected** |
| Qwen3-8B (Ollama tag `qwen3:8b-q4_K_M`) | Q4_K_M, 8.19 B params, 5.2 GB | Apache-2.0 | Verified (Ollama library page) | Run by Ollama |
| Qwen3.5-9B (`qwen3.5:9b`) | 6.6 GB | Apache-2.0 | Verified | Rejected for now (VRAM, R2) |
| Qwen2.5-3B | — | Qwen Research License (non-commercial) | Known restriction | Rejected |
| Ollama | ≥ the version recorded in `models.lock` | MIT | Confirm at adoption | Separate local service |
| Rendering engine (custom, R6) on skia-python | latest | BSD-3-Clause (Skia: BSD-style, verified; skia-python wrapper: confirm at adoption) | Partly verified | In-process |
| FFmpeg + libx264 | system package | FFmpeg LGPL-2.1+, GPL-2+ when built with libx264 | Known | System executable, not bundled |
| Remotion | — | Remotion License: free only for individuals and companies of ≤3 people | Verified | **Rejected** |
| trafilatura | ≥ 1.8.0 (2.x) | Apache-2.0 since 1.8.0 (GPL before) | Verified | In-process (R11) |

**Rationale**: Principle II requires licenses compatible with the intended distribution and
documented before adoption. Keeping copyleft code out-of-process means the decision on the
product's own license does not block the MVP.

**Alternatives considered**: Choosing GPL-3.0 for the whole product now (simplest for Piper, but
an irreversible choice the owner has not made); MIT Piper fork (archived, its binary still links
espeak-ng, so the GPL question does not go away).

---

## R2. Language model: Qwen through Ollama, fixed configuration

**Decision**: `qwen3:8b-q4_K_M` (Qwen3-8B, 8.19 B parameters, Q4_K_M quantization, about 5.2 GB),
served by a local Ollama bound to `127.0.0.1`.

**Fixed benchmark configuration** (recorded in `models.lock` and in every benchmark report):

| Setting | Value |
|---|---|
| Model | `qwen3:8b-q4_K_M`, manifest digest pinned in `models.lock` |
| Context window (`num_ctx`) | 8192 tokens |
| KV cache | f16 (Ollama default) |
| Thinking mode | off (`think: false`) |
| Temperature / seed | 0.3 / 1234 for writing steps; 0.0 / 1234 for the meaning check |
| Output | JSON-schema constrained (`format` parameter), then validated (R12) |
| Keep-alive | 10 minutes |

**VRAM budget on an 8 GB GPU**: weights ≈ 5.2 GB + KV cache at 8192 tokens ≈ 1.2 GB (36 layers ×
8 KV heads × 128 dims × 2 × 2 bytes ≈ 147 KB/token) + compute buffers ≈ 0.4–0.6 GB → **≈ 6.8–7.0 GB**,
leaving headroom for the desktop. Speech (R4) and rendering (R6) run on the CPU, so they do not
compete for video memory.

**How long articles fit in 8192 tokens**: no prompt ever contains the whole article. Analysis is
map-reduce (R12): each section chunk (≤ 4,500 tokens of article text) yields candidate facts with
verbatim quotes; later steps cite fact IDs instead of re-reading the article.

**Meaning check (FR-025a)**: same model, temperature 0, natural-language-inference style prompt,
3-way rating with a reason. SC-004a (≥ 80 % of seeded unsupported statements caught) is measured
by the evaluation suite on the baseline GPU (R16).

**Rationale**: Fits the baseline GPU with no CPU offload; Apache-2.0; one model for writing and
checking keeps setup to a single download.

**Alternatives considered**:
- Qwen3.5-9B (Apache-2.0, 6.6 GB in Ollama): likely better quality, but 6.6 GB + cache + desktop
  leaves almost no headroom on 8 GB; risk of partial CPU offload that breaks SC-018. Kept as a
  candidate: switching requires a plan amendment backed by a benchmark showing no offload at
  `num_ctx` 8192 and equal or better SC-004a.
- Qwen3-4B: fits easily but weaker at the entailment judgments the meaning check needs.
- A dedicated NLI model for the meaning check: faster, but a second model download and a second
  runtime; deferred.

---

## R3. One-time model setup (question 2, NFR-001a)

**Can Ollama's own download meet the rules?** Mostly, with additions by the product:

| Rule | Ollama `/api/pull` alone | What the product adds |
|---|---|---|
| Fixed sources | Pulls from the Ollama registry by tag; tags can move | Source = `registry.ollama.ai/library/qwen3:8b-q4_K_M`, plus the **manifest digest pinned in `models.lock`**. After pulling, the product compares the installed digest (`/api/show`/`/api/tags`) with the pin; on mismatch it deletes the model (`/api/delete`) and reports "model source changed" |
| User consent first | No | Setup screen lists each model (name, size, license, source); nothing is requested until the user agrees |
| Checksum verification | Yes: each blob's sha256 is checked against the manifest ("verifying sha256 digest") | Manifest digest pin closes the loop: the pinned manifest fixes every blob digest |
| Resumable | Yes: re-running a pull resumes partial blobs (third-party reports; confirm at adoption) | Setup job is resumable; the product simply re-issues the pull |

**Voice and other files** (Piper voice `.onnx` + `.onnx.json`): downloaded by the product's own
downloader from `huggingface.co/rhasspy/piper-voices` at a **pinned revision commit**, using HTTP
Range requests for resume, sha256 verification against `models.lock`, and atomic rename into place
only after verification. Files failing verification are deleted and reported.

**Alignment patch**: the voice is patched for alignments once, after its checksum is verified
(R5). The patched file's sha256 is also pinned, so later integrity checks use the patched hash.

**After setup**: everything works offline. A start-up integrity check compares installed digests
and file hashes with `models.lock`; anything missing or wrong marks the dependent steps as
unavailable and points to setup.

**Prerequisites not installed by the product**: Ollama itself and FFmpeg are installed by the user
(documented in [quickstart.md](quickstart.md)); the setup screen detects them and their versions.

**Alternatives considered**: Downloading the official Qwen GGUF from Hugging Face and importing it
with `ollama create`: fully pinned, but the product would then own the chat template and
thinking-mode handling, and the import temporarily doubles disk use. Kept as the fallback if the
registry tag's digest changes and a pin update is not acceptable.

---

## R4. Speech: Piper sidecar with one English voice

**Decision**: Piper v1.9.1 runs in its **own virtual environment** as a long-lived sidecar process
(`tts-sidecar/`). The product sends JSON lines over stdin (sentence text, synthesis settings) and
receives WAV PCM plus alignment data. The sidecar is a small GPL-3.0-or-later program in its own
directory with its own license file. Voice: `en_US-ljspeech-high` (22,050 Hz, mono, single US English
female speaker).

**Synthesis unit**: one call per **sentence**, which keeps natural intonation and gives exact
sentence boundaries. Sentences are joined with a fixed 250 ms pause; scene audio = lead-in +
sentences + tail, padded to a whole number of frames (1/30 s).

**Runtime**: CPU (onnxruntime). A 60 s narration takes on the order of seconds, and video memory
stays free for the language model.

**Duration estimate calibration**: at setup, the product synthesizes a fixed calibration paragraph
and stores the voice's measured words-per-minute. Script and storyboard estimates use it instead of
the generic 150 wpm, which tightens SC-012.

**Alternatives considered**: Importing Piper in-process (would make the product a combined work
with GPL code); onnxruntime-gpu (competes with the language model for video memory).

---

## R5. Subtitle timing within 0.25 s (question 3, SC-013)

**Decision**: Use **Piper's own phoneme alignments** (experimental API in piper1-gpl): the voice is
loaded with `include_alignments=True` (or patched once on disk with
`python3 -m piper_tts.patch_voice_with_alignment`; needs the `piper-tts[alignment]` extra / `onnx`
package). Each audio chunk then carries `phoneme_id_samples` / `phoneme_alignments`: the number of
audio samples per phoneme.

**Word timings**: Piper phonemizes each sentence and word boundaries appear as space phonemes, so
cumulative sample counts ÷ 22,050 give each word's start and end. These are mapped back to the
narration text's words with a sequence alignment, so numbers and symbols that espeak expands
("12.5%" → several spoken words) still map to the right written token.

**Cue building** (pure domain logic, unit-tested): split into cues of ≤ 2 lines × 42 characters
at sentence or clause boundaries where possible; cue start = first word start, cue end = last word
end (+ a small hold), with at least 1 s on screen (FR-054). Because each sentence is synthesized
separately, sentence starts are exact even without alignments.

**Fallback** (if alignments are unavailable or inconsistent, e.g. sample totals do not match the
audio length within 1 %): within a sentence, distribute time by phoneme count from the phonemizer
output; this is logged and counted. The SC-013 check in the evaluation suite fails if any cue in the
benchmark set used the fallback with an estimated error above 0.25 s.

**Verification** (decision A9, 2026-12-15): no forced-aligner dependency. A small fixed **golden
set** of 3 scenes is stored as a fixture. For each scene it holds:
- the narration text;
- the sidecar output captured once with the pinned voice and synthesis parameters (WAV plus
  alignment data);
- word onsets annotated by hand on that WAV, following
  `backend/tests/eval/sc013_annotation_protocol.md`.

Two checks use it:
- **SC-013 check** (no marker; fast, runs in the default suite): feeds the stored sidecar output through
  the product's word-timing and cue pipeline and requires every cue to start within 0.25 s of the
  annotated onset of its first word.
- **Drift check** (marked `gpu`; needs the installed voice): re-synthesizes the 3 scenes and fails
  when the output no longer matches the stored output, so that a voice or Piper change forces
  re-annotation.

**Alternatives considered**: Whisper-family word timestamps (MIT): an extra 0.1–1.5 GB model and
recognition errors on technical words. torchaudio MMS forced alignment: weights are CC-BY-NC,
rejected. aeneas: AGPL, rejected. Montreal Forced Aligner: heavy install.

---

## R6. Rendering engine

**Decision**: A small **custom whiteboard renderer** in Python on **skia-python** (Skia, BSD), behind
the `RenderEngine` port, piping raw frames to a **system FFmpeg** executable.

- **SVG → strokes**: graphics (all generated or library SVG, sanitized, R7) are parsed with
  `svgelements` into absolute path segments, then into `skia.Path` objects in drawing order.
- **Progressive drawing**: `skia.PathMeasure.getSegment(d0, d1)` draws exactly the newly revealed
  part of each stroke onto a persistent "board" surface, so each frame only draws new ink.
- **Hand follows the tip**: `PathMeasure.getPosTan(d)` gives the pen-tip position and tangent at
  the current length; the hand PNG is drawn with its marker-tip anchor at that point, with a small
  tangent-based tilt. Between strokes the hand travels along an eased path; it leaves the frame
  when idle for more than 1 s (FR-046).
- **Text**: drawn with a handwriting-style font; revealed glyph by glyph with an advancing clip,
  and the hand tracks the reveal edge on the baseline.
- **Filled areas** (e.g. bars): outline first, then hatching strokes, so everything on the board
  is drawable ink.
- **Hand-drawn look**: a deterministic, seeded wobble applied to paths (no randomness between
  runs, so cache keys stay stable).
- **Transitions** are **self-contained per scene** so scenes can be rebuilt alone (R9): *cut* =
  nothing; *fade* = the scene fades out to the blank board at its end and the next fades in (a fade
  through white); *board wipe* = an eraser pass clears the board at the end of the scene.
- **Output**: exact 1920×1080 (or 960×540 preview) RGBA frames at exactly 30 fps, piped to FFmpeg:
  `libx264`, `yuv420p`, CRF 20 / preset `medium` (final) or CRF 26 / preset `veryfast` (preview),
  closed GOP so segments concatenate without re-encoding. Audio is encoded once at final mux as AAC-LC
  48 kHz (R9).
- **Scene still** (FR-039): the same renderer draws the scene's final state without the hand to a
  PNG.

**Rationale**: Needs exactly two primitives (partial path, point at length), which Skia provides
natively. Frame-exact, deterministic, CPU-only (video memory stays free), fast. Expected throughput
is well above real time at 1080p, comfortably inside SC-021. The engine sits behind a port, so the
domain never depends on it (Principle IV).

**Alternatives considered**:
- **Manim Community** (MIT): has progressive "Create" animations, but is built around mathematical
  objects; per-frame hand anchoring and sentence-synced timing would fight its scene model; slower
  Cairo rendering at 1080p.
- **Remotion**: license requires payment for companies over 3 people; conflicts with zero-cost.
- **Motion Canvas / browser-based (headless Chromium)**: adds a browser runtime to the render path;
  frame timing and determinism are harder.
- **pycairo**: LGPL/MPL dual-licensed and fine, but its path measuring must be reimplemented;
  Skia has it built in.

---

## R7. Visual assets: illustrations, hand, fonts, SVG safety

**Decision**

- **Conceptual illustrations (FR-042)**: a curated subset (~300) of **Tabler Icons** (MIT,
  stroke-based line art, so every icon is drawable ink), each with keywords for selection. When no
  icon fits, the storyboard falls back to labelled programmatic shapes. No image generation of any
  kind.
- **Technical diagrams and charts**: generated **programmatically** from a typed visual spec (see
  [contracts/visual-spec.md](contracts/visual-spec.md)). The language model never writes raw SVG:
  it fills a spec (nodes, edges, series values with fact references), and the product lays it out.
  Layouts: process flow, cycle, hierarchy, comparison, bar chart, line chart, key-number callout.
- **Hand**: one realistic photo of a hand holding a marker, owned by the project (shot or
  commissioned for it, released under the project's license or CC0), cut out as PNG with alpha, with
  a metadata file giving the marker-tip anchor point. Until it exists, a clearly marked placeholder
  is used in development only; the Polish phase checkpoint requires the real asset.
- **Fonts**: a handwriting-style font for board text (e.g. Kalam, SIL OFL 1.1) and a highly legible
  font for subtitles (Atkinson Hyperlegible, SIL OFL 1.1). Bundled locally; nothing is fetched at
  build or run time.
- **SVG sanitization (FR-043)**: an allowlist sanitizer runs on every SVG at import and before
  rendering. Allowed: `svg`, `g`, `path`, `line`, `polyline`, `polygon`, `rect`, `circle`, `ellipse`,
  geometric and stroke attributes, `transform`. Removed: scripts, `foreignObject`, `use`/`href`,
  `image`, `style`, `text` (text is drawn by the renderer), event handlers and external references.
  Parsing uses `defusedxml`. The UI never injects SVG into the page: it shows PNG stills.

**Alternatives considered**: Open Doodles (CC0, but filled shapes, not drawable strokes); Lucide
(ISC, also good; smaller set); a local image-generation model (forbidden by FR-042).

---

## R8. Job runner: one heavy step at a time, saved queue, user-chosen resume (question 4)

**Decision**: A persistent job queue in SQLite, executed by a separate **worker process** started
and supervised by the application.

- **Lanes**: one **heavy lane** with exactly one slot (language model, speech, video rendering,
  per FR-005a) and one **light lane** for extraction, fetching, still previews, system checks and setup downloads.
  Scene stills are counted as light: they are a single frame, not video rendering (interpretation
  recorded in [plan.md](plan.md)).
- **Order**: FIFO by a monotonically increasing `queue_seq`.
- **Job states**: `queued → running → completed | failed | cancelled`, plus `interrupted` and `held`
  (see [data-model.md](data-model.md#job-and-jobunit-research-r8)).
- **Work units**: each job is split into units (a section chunk, a scene's audio, a scene's video
  segment, a model file). A unit is complete only when its output is committed to the cache (R9).
  On resume, completed units are skipped.
- **Start-up rule (FR-061, FR-005a)**: any job found `running` becomes `interrupted`; any `queued`
  job becomes `held`. Nothing starts. The UI shows interrupted jobs first, then held jobs in
  original order; the user resumes all, some or none. Resumed jobs re-enter the queue (interrupted
  ones ahead of held ones, original order kept); jobs not resumed become `cancelled` with reason
  "not resumed", and their steps show as not started.
- **Dependency invalidation**: every job records its input artifacts (kind, id, version). Editing
  an artifact cancels **queued** jobs that depend on it, with a message (FR-005a). A **running** job
  that depends on it is cancelled only after the user confirms, because its output would no longer
  match an approved input (FR-003). Mechanism (decision A4): the script and storyboard `PATCH`
  endpoints answer `409 running_job_conflict` naming the job; the client repeats the request with
  `confirm=true`, and the server cancels the job and applies the edit.
- **Separate audio and render steps** (decision A2): `generate_media` (scene audio, word timings,
  cues, timing plans) is a user-started heavy job of its own. `render_preview` and `render_final`
  are started separately, so the user can listen to every scene first (FR-051).
- **URL intake** (decision A1): URL fetching and every check run as an `intake_url` job in the
  light lane, which has no project. The project is created only on success (see R10). When the
  page declares a full-text PDF, the job completes with the intake waiting for the user's choice
  (`needs_choice`); the choice starts a new `intake_url` job, so no job waits on the user.
- **Cancellation**: a cancel flag checked between units; child processes (FFmpeg, Piper requests)
  are terminated; an Ollama request is aborted by closing its stream.
- **Progress**: the worker writes progress (units done/total, current unit, ETA) at least every 2 s;
  the API pushes it to the UI over Server-Sent Events (NFR-005: every ≤ 5 s).
- **Crash safety**: the worker is a separate process; if it dies, the supervisor marks the running
  job `interrupted` and restarts the worker idle. API responsiveness does not depend on heavy work.

**Alternatives considered**: Celery/RQ (needs a broker; overkill for one user); in-process thread
pool (a crash in native code would take the API down; GIL contention hurts NFR-005).

---

## R9. Caching keyed on inputs and per-scene rebuilds (question 5)

**Decision**: Content-addressed storage from day one.

- **Blob store**: every file (uploaded PDF, fetched HTML, figure crops, WAVs, stills, video
  segments, exports) is stored under `blobs/sha256/<2>/<62>` by content hash and never overwritten.
- **Cache key** = sha256 of canonical JSON
  `{kind, schema_version, engine_versions, inputs: {name: hash}, params}`. Engine versions include
  renderer version, model digest, voice hash, prompt-template version, font and asset-library
  hashes, so changing any of them invalidates exactly the dependent entries.
- **Per-scene chain** (a change to one scene invalidates only its own links):

  | Artifact | Key inputs |
  |---|---|
  | Scene visual plan | scene visual spec (canonical JSON), asset-library hash, layout engine version |
  | Scene audio | normalized narration text, voice hash, synthesis params, sidecar version |
  | Scene word timings and cues | scene audio key, cue rules version |
  | Scene timing plan | visual plan key, audio duration, transition, timing rules version |
  | Scene video segment | timing plan key, cues key, resolution, fps, encoder params, hand-asset hash |
  | Attribution segment | attribution text, resolution, renderer version |
  | Final video | ordered segment keys, full-audio key, mux params |

- **Video assembly**: segments are video-only H.264 with subtitles burned in. The final file uses
  FFmpeg's concat demuxer with stream copy (no re-encode) plus one AAC encode of the concatenated,
  frame-padded narration track. Rebuilding one scene re-renders one segment, re-concatenates and
  re-encodes ~60 s of audio, which is how SC-015 (≤ 35 %) is met.
- **Language-model outputs** are cached the same way (key includes prompt version and model
  digest), so the meaning check re-runs only for statements whose text or quotes changed.
- **Garbage collection**: unreferenced blobs are collected when a project is deleted, or on user
  request, never during a job.

**Alternatives considered**: Timestamp-based "dirty" flags (fragile, misses engine changes);
re-encoding the whole video on every change (breaks SC-015).

---

## R10. Safe URL fetching (question 6, part 1: FR-007 to FR-010, NFR-009)

**Decision**: One fetcher module used for every network request (articles, robots.txt, figure
images), built on `httpx` with proxies disabled (`trust_env=False`) and redirects handled manually.

- **URL validation**: `http`/`https` only; no user-info (credentials); host must be a DNS name or a
  public IP literal; IDNA-normalized.
- **SSRF**: resolve the host once; reject if **any** resolved address is private, loopback,
  link-local, multicast, reserved, unspecified, CGNAT (100.64.0.0/10), IPv4-mapped/NAT64 forms of
  these, or a known metadata address (169.254.169.254, fd00:ec2::254). Then **connect to the
  validated IP** (pinned) while sending the original host in `Host`/SNI, which closes the DNS
  rebinding window.
- **Redirects**: at most 5; each hop is validated as a new request (scheme, credentials, resolved
  address), and a hop to a new host triggers that host's robots.txt check.
- **Limits**: 30 s overall deadline per request; streamed reads that abort past the cap
  (50 MB PDF, 10 MB HTML, 10 MB per image, 500 KiB robots.txt), counting decompressed bytes.
- **Content type**: decided from the bytes (`%PDF-` magic; HTML markers after charset detection;
  PNG/JPEG/GIF/WebP magic for figures; SVG images are refused). Anything else → "unsupported
  content type".
- **Identity**: `User-Agent: ResearchWhiteboard/<version> (local article-to-video tool)`; no
  cookies, no auth headers, no referrer; no contact details (privacy).
- **robots.txt** (FR-010, constitution VI), parsed with **Protego** (RFC 9309 wildcards):

  | Response for `/robots.txt` | Outcome |
  |---|---|
  | 2xx, parses as robots rules | Obey rules for our user agent; honour `Crawl-delay` between figure fetches (capped at 10 s) |
  | 404 or 410 | **Absent**: only the submitted URL and the images it directly references, one at a time |
  | 401, 403, other 4xx, 5xx, timeout, network error, > 5 redirects | **Unreadable** → fetch nothing from that site |
  | 2xx but HTML or unparseable content | **Unreadable** → fetch nothing (constitution: "content that cannot be parsed") |

  The outcome is stored on the source record (FR-010) and never treated as copyright permission.
- **Politeness (NFR-009)**: all fetches are sequential; at most one request to any site at a time;
  only the page, its robots.txt and its figure images.
- **Access restrictions (FR-009)**: HTTP 401/402/403 → "not publicly accessible". Page signals:
  schema.org `isAccessibleForFree: false`, a password field in the main content, or a short main
  text plus subscription/sign-in prompt patterns → rejected. Anything not caught is still stopped by
  the meaningful-article check (FR-017, SC-008). There is no retry with another identity, mirror or
  archive.

- **URL intake** (decision A1, 2026-12-15): a submitted URL becomes an **intake**, not a project,
  and does not appear in the project list. The `intake_url` job runs every check:
  - URL, SSRF, robots.txt, access, size and content type (this section);
  - extraction, language and meaningful article (R11).

  Only when all of them pass are the Project, Source and Article created, in one transaction.
  A rejection deletes the intake and everything it fetched, and leaves the specific error on the
  job. A declared full-text PDF pauses the intake for the user's choice (FR-016). A re-fetch
  (FR-020) runs the same pipeline for an existing project. See
  [data-model.md](data-model.md#intake-url-submission-decision-a1).

**Alternatives considered**: `urllib.robotparser` (no RFC 9309 wildcard support); requests (same
SSRF work, no async streaming); letting trafilatura fetch (bypasses all of the above, so forbidden).

---

## R11. Article extraction with no site-specific code (question 6, part 2)

**Decision**

- **HTML**: `trafilatura` (Apache-2.0) on the already-fetched HTML string (never its own fetcher),
  with structure, tables and images kept (XML output). Metadata is merged from generic standards
  only: Highwire `citation_*` meta tags (also gives `citation_pdf_url` for FR-016), JSON-LD
  `ScholarlyArticle`/`Article`, OpenGraph, Dublin Core, then trafilatura/htmldate. No per-domain
  rules anywhere. A unit test fails if the extraction package contains domain names.
- **PDF**: `pypdf` for structural validation (encryption, page count); `pdfplumber`/`pdfminer.six`
  (MIT) layout analysis for text blocks with font size and weight; `pypdfium2` to render figure
  crops. Headings are detected from font statistics and numbering patterns; repeated headers and
  footers are removed; standard sections are classified from heading synonyms. PDF parsing runs in a
  child process with a time and memory limit. PyMuPDF is rejected (AGPL).
- **Common article form** (FR-018): both paths produce the same `Article` model: ordered blocks with
  stable IDs and character offsets into one canonical `article_text`, plus a location
  (`PdfLocation{page}` or `HtmlLocation{url, section_heading}`). See [data-model.md](data-model.md).
- **Language**: `lingua-language-detector` (Apache-2.0) on the main text only.
- **Meaningful-article check** (FR-017): ≥ 300 words, ≥ 3 prose paragraphs (≥ 40 words each), link
  density < 0.3, English. The failure reason is reported ("looks like a listing page", "too short").
- **Sentences**: `pysbd` (MIT) for segmentation, tuned for abbreviations in scientific text.
- **Figures**: PDF image objects plus "Figure N" caption proximity; HTML `<figure>`/`<img>` with
  captions, fetched by R10 (≤ 30, ≤ 10 MB). Stored for reference only (FR-021a); the text-only model
  sees captions and table values, never pixels.
- **Script-only pages**: if raw HTML has script-heavy markers and the main text is short → "content
  needs scripts to appear" (FR-022).
- **Multi-page detection**: `rel="next"` or pagination patterns → a warning, never a fetch.
- **Reference list** (decision A10): the section whose heading is classified as references,
  bibliography, works cited or literature cited (same classifier style as the standard sections) is
  split into entries and stored as `Article.references`; used by the citation check (R12).
- **Formula marking** (decision A11): blocks containing formulas or mathematical notation get
  `has_formula = true`. Signals are generic for every site and paper:
  - **PDF**: any text run in a math font (font names containing `Math`, or the TeX math fonts
    `CMMI`, `CMSY`, `CMEX`, `MSAM`, `MSBM`), or mathematical characters making up at least 15 % of
    the block's non-space characters, with at least 3 of them. Mathematical characters are Unicode
    category `Sm`, the Mathematical Alphanumeric Symbols block (U+1D400–U+1D7FF) and Greek letters.
    A single symbol such as α in a p-value sentence does not mark the block. These are starting
    values (approved 2026-12-15): if the extraction tests (T101 fixtures, T120) or the SC-006 set
    show misclassified blocks, the thresholds are recalibrated and the new values recorded here;
  - **HTML**: MathML, TeX delimiters, and images with TeX `alt` text.

**Alternatives considered**: readability-lxml (Apache-2.0, weaker metadata); headless browser
rendering (out of scope: never execute page scripts).

---

## R12. Traceability and verification pipeline

**Decision**: Quotes are created **once** and everything else cites them by ID.

1. **Fact extraction (map)**: per section chunk, the model returns candidate facts typed as
   problem / method / contribution / finding / limitation / other, each with a **verbatim quote**
   and the block ID it came from.
2. **Quote verification** (deterministic, FR-024): normalize both sides (Unicode NFKC, ligatures,
   de-hyphenation at line breaks, whitespace, quote and dash variants) and require an exact substring
   match inside the cited block, or that block plus its neighbour in the same section/page. The match
   yields the exact character offsets. Unmatched facts are dropped and logged; they never reach the user.
3. **Analysis (reduce)**, **script**, **storyboard** and **regenerations** reference fact IDs only;
   the schema has no field for new quotes. Unknown fact IDs fail validation and trigger a retry (max 2),
   then an error for that step.
4. **Number check** (FR-025): extract numbers from the statement (digits, decimals, percentages,
   ranges, scientific notation, p-values, years, spelled numbers zero–twenty) and require each
   normalized value to appear in at least one referenced quote. Rounding is not forgiven: "about 45 %"
   for a quoted 45.3 % is flagged as `number_unmatched`. The flag **cannot be accepted** (decision
   N1; SC-003): it clears only when the number is corrected to match the passage, the statement is
   re-sourced to a passage containing the number, or the statement is removed.
5. **Meaning check** (FR-025a): the model rates each sourced statement against its quotes as
   supported / not supported / unclear, with a reason. Timeouts, errors or invalid output become
   **unclear** (edge case). Results are cached per (statement, quotes, model digest, prompt
   version). **Formulas** (decision A11): a statement whose reference points to a block marked
   `has_formula` is rated **unclear** without asking the model, with a fixed reason, and the flag
   **cannot be accepted** (`acceptable = false`; accept requests get `409
   formula_statement_not_acceptable`). It clears once no referenced block has `has_formula`: the
   user re-sources the statement, sets it to connective, or removes it (a text-only edit keeps the
   flag). This applies the spec edge case "formulas that
   cannot be read reliably are not narrated as facts" deterministically; prompts still ask for
   spoken form.
6. **Citations** (FR-026, decision A10): the schema has no citation field. Any reference-like
   pattern (author-year, [n], DOI) in generated text must match an entry of `Article.references`
   (the detected reference or bibliography section). Otherwise it is flagged as
   `unsupported_citation` and blocks approval. The flag **cannot be accepted** (decision N1; FR-026):
   it clears only when the citation is removed, or the statement is removed. When no reference
   section was detected, every citation pattern is flagged.
7. **User-written text**: marked `user_written`; a sentence the user marks as factual without a
   fact reference is shown as unsourced and blocks approval unless accepted (FR-031). The
   acceptable flags are listed in [contracts/http-api.md](contracts/http-api.md) under `Blocker`.

---

## R13. Frontend and local server

**Decision**

- **Next.js** (MIT) with **static export** (`output: 'export'`), client-side rendering only, served
  by the FastAPI app from the same origin. Node.js is needed only to build, not to run. Telemetry is
  disabled in all scripts (`NEXT_TELEMETRY_DISABLED=1`); no remote fonts, images or analytics.
- **FastAPI** (MIT) + Uvicorn, bound to `127.0.0.1` on a configurable port. Protections for a local
  web server: Host header allowlist (blocks DNS rebinding), Origin check plus a per-launch SameSite
  token on every state-changing request (blocks cross-site requests from other tabs), upload
  streaming with the 50 MB cap, no filesystem paths in any response.
- API types are generated from FastAPI's OpenAPI schema into the frontend with **openapi-typescript**
  (decision A12; MIT, checked against the npm registry on 2026-12-15 at version 7.13.0;
  dev-only, never shipped), so UI and API stay in step.

**Conflict check**: Next.js and FastAPI both comply; the adjustments are static export and
telemetry off (see plan's preference table).

**Alternatives considered**: Next.js server mode (an extra Node runtime process for no benefit to a
single local user); Tauri/Electron desktop shell (more packaging work; the spec leaves the form open).

---

## R14. Hardware check (NFR-011)

**Decision**: Before the first GPU-dependent step (and on the system screen):

1. RAM ≥ 16 GB (`psutil`), free disk ≥ 30 GB in the data directory.
2. NVIDIA GPUs: `nvidia-ml-py` (NVML) reports total and free video memory and the driver; total
   ≥ 7.5 GB required ("about 8 GB").
3. **Load probe**: a minimal request to Ollama, then `/api/ps`; if `size_vram < size` the model is
   partly on the CPU → warning that times will exceed the benchmarks.
4. No supported GPU / below minimum → the UI lists which steps cannot run; input, extraction and
   editing stay usable.

**Supported GPUs**: NVIDIA with a CUDA driver supported by the pinned Ollama version is the
benchmarked path. AMD ROCm GPUs that Ollama supports pass the load probe but are not benchmarked in
the MVP.

---

## R15. Logging and diagnostics (NFR-006, Principle V)

**Decision**: Python `logging` with a JSON-lines formatter. Every record carries `stage`,
`project_id`, `job_id`, `unit`, `duration_ms`, `outcome` and `error_code`. A redaction filter rewrites
the data directory, home directory and any absolute path to placeholders, and drops header values.
Logs rotate daily in the data directory. **Export diagnostics** produces a zip of redacted logs plus
the hardware/model report for bug reports. User-facing errors use stable error codes with fixed,
path-free messages (catalogue in [contracts/http-api.md](contracts/http-api.md#errors)).

---

## R16. Testing strategy (Principle V: tests in every phase)

Tests fall into three groups: **default** (no marker; fast; run after every change), **`eval`**
(slow, CPU only; run at every phase checkpoint on any machine, with or without a GPU) and **`gpu`**
(needs the benchmark machine: its GPU, Ollama or an installed model, the language model or the
voice; run at checkpoints on the benchmark machine). The default run
is `pytest -m "not eval and not gpu"` (set through `addopts`); markers are registered with
`--strict-markers`, so an unregistered marker fails the run. `scripts/check.sh` runs the default
group, and `scripts/check.sh --eval` adds the `eval` group.

| Layer | Tools | Runs | Covers |
|---|---|---|---|
| Unit (domain) | pytest, Hypothesis (MPL-2.0, test-only) | every change | approvals, durations, number check, quote matching, cue building, timing planner, cache keys, queue state machine |
| Adapter integration | pytest; local HTTP test server with an injectable resolver (simulates private IPs, redirects, robots variants); fixture PDFs generated with reportlab (BSD) | every change | extraction, fetcher/SSRF/robots, SQLite repos, FFmpeg encode (ffprobe asserts), Piper sidecar |
| Contract | pytest against the OpenAPI schema; fake ports implement the same Protocols | every change | API and port contracts |
| Model-dependent evaluation | pytest marker `gpu` (needs the GPU, Ollama or an installed model) | at phase checkpoints | SC-003, SC-004a, SC-018–021 benchmarks, SC-013 drift check |
| Slow tests without a GPU (decision A13 and its 2026-12-15 follow-ups) | pytest marker `eval` (in `backend/tests/eval/`, or in `integration/` for T240); no GPU needed | at every phase checkpoint, on any machine (`scripts/check.sh --eval`) | SC-006 PDF extraction on committed openly licensed PDFs; SC-022 no-figures check on a rendered preview and full 1920×1080 video |
| Fast model-free evaluation (decision A9) | pytest, **no marker**, in `backend/tests/eval/` | every change | SC-013 golden-set check |
| Frontend | Vitest + Testing Library; Playwright (Apache-2.0) end-to-end against a backend with fake model adapters | every change / checkpoints | flows, approvals, queue UI |

Language-model steps are tested with a **deterministic fake model adapter** replaying recorded
JSON, so the default test run needs no GPU and no network.

**Test articles** (decision A8): only articles licensed CC-BY or more permissively (for example
PLOS, eLife, or arXiv papers under CC-BY) are committed. They live under
`backend/tests/fixtures/corpus/open/`, and `backend/tests/fixtures/corpus/MANIFEST.toml` records
each one's source URL, license, retrieval date, attribution and sha256. Articles that are not
openly licensed are never committed. They are listed in the manifest with `committed = false`, and
`backend/tests/fixtures/corpus/download.py` fetches them into the git-ignored
`backend/tests/fixtures/corpus/external/`. Synthetic fixtures are unaffected.

---

## R17. Runtime, packaging and data location

**Decision**: Linux first (Ubuntu 24.04 LTS reference). Python 3.12 managed with `uv`; Node.js 22
LTS for building the UI only. One command starts the app (API + worker supervisor + Piper sidecar on
demand) and opens the browser at `http://127.0.0.1:<port>`. Data lives in
`$XDG_DATA_HOME/research-whiteboard/` (default `~/.local/share/research-whiteboard/`): `app.db`
(SQLite, WAL mode), `blobs/`, `models/` (voice files), `logs/`.

**Reference benchmark machine** (instance of the spec's baseline): NVIDIA GeForce RTX 4060 8 GB (or
another 8 GB NVIDIA card), 8-core desktop CPU (e.g. Ryzen 7 7700 / Core i7-12700 class), 16 GB RAM,
NVMe SSD, Ubuntu 24.04. Every benchmark report records the actual hardware, driver, Ollama version
and `models.lock` hash.

---

## Sources

- Piper (piper1-gpl): https://github.com/OHF-Voice/piper1-gpl , releases:
  https://github.com/OHF-Voice/piper1-gpl/releases , alignments:
  https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/ALIGNMENTS.md
- Piper voices: https://huggingface.co/rhasspy/piper-voices ;
  ljspeech card: https://huggingface.co/rhasspy/piper-voices/raw/main/en/en_US/ljspeech/high/MODEL_CARD ;
  lessac licence: https://www.cstr.ed.ac.uk/projects/blizzard/2013/lessac_blizzard2013/license.html
- Qwen3 8B in Ollama: https://ollama.com/library/qwen3:8b-q4_K_M ;
  Qwen3.5-9B: https://huggingface.co/Qwen/Qwen3.5-9B , https://ollama.com/library/qwen3.5:9b
- Ollama pull verification/resume (third-party, confirm at adoption):
  https://runaihome.com/blog/ollama-blob-digest-verify-model-integrity-2026/ ,
  https://localaimaster.com/blog/ollama-pull-stuck-slow-download
- trafilatura license: https://pypi.org/project/trafilatura/ ,
  https://www.github.com/adbar/trafilatura/blob/master/HISTORY.md
- Skia PathMeasure: https://skia.googlesource.com/skia/+/main/include/core/SkPathMeasure.h ,
  skia-python: https://kyamagu.github.io/skia-python/reference/skia.PathMeasure.html
- Remotion license: https://www.remotion.dev/docs/license/faq.md ,
  https://github.com/remotion-dev/remotion/blob/main/LICENSE.md
