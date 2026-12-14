# Contract: Domain ports (internal module boundaries)

**Plan**: [../plan.md](../plan.md)

Principle IV: business logic depends only on these typed interfaces (Python `Protocol`s in
`backend/src/rwb/ports/`). Adapters in `backend/src/rwb/adapters/` implement them; FastAPI, Next.js,
Ollama, Piper, Skia and FFmpeg are never imported by `domain/` or `application/`. An import-linter
contract test enforces this.

Every port has (1) a real adapter, (2) a deterministic fake used by unit and contract tests, and
(3) a shared contract test suite that both must pass.

All inputs and outputs are typed models from `domain/`; untyped dicts never cross a port.

## LanguageModelPort

```text
generate_structured(request: LlmRequest[T]) -> LlmResult[T]
    request: prompt_id, prompt_version, messages, output_schema (type T), temperature, seed,
             max_output_tokens, cancel_token
    result:  value: T (already schema-valid), raw_hash, model_fingerprint, tokens_in, tokens_out,
             duration_ms
    errors:  LlmUnavailable, LlmOutputInvalid (after max retries), LlmCancelled, LlmOutOfMemory
fingerprint() -> str          # model digest + runtime version
health() -> LlmHealth         # reachable, model installed, digest matches models.lock
```

Schema validation happens in the adapter **and** again in the application layer (constitution III:
validate all model output before use).

## SpeechPort

```text
synthesize(sentences: list[str], voice: VoiceRef, params: SynthesisParams, cancel_token)
    -> SpeechResult { wav: bytes (22.05 kHz mono PCM), sentence_spans[], word_timings[],
                      alignment_source: piper|fallback }
voice_fingerprint() -> str
calibrated_words_per_minute() -> float
```

The real adapter manages the GPL sidecar process (JSON lines over stdio) and restarts it on crash.

## Fetcher port (safe network access)

```text
fetch_article(url: str, cancel_token) -> FetchedDocument { final_url, format: pdf|html, bytes_hash,
                                                           robots_outcome, retrieved_at }
fetch_figure(url: str, robots_ctx, cancel_token) -> FetchedImage | FigureSkipped(reason)
    errors: InvalidUrl, AddressNotAllowed, RobotsDisallowed, RobotsUnreadable, NotPubliclyAccessible,
            TooManyRedirects, TimedOut, TooLarge, UnsupportedContentType, Unreachable, NotFound
```

The resolver and clock are injectable, so SSRF, redirect and robots behaviour is tested offline.

## ExtractorPort

```text
extract_pdf(blob: BlobRef, limits) -> Article
extract_html(html: bytes, final_url: str, limits) -> Article | HtmlRejected(reason)
```

Both return the same `Article` type (FR-018), including `references` (decision A10) and the
per-block `has_formula` flag (decision A11). Neither performs network access.

## RenderEnginePort

```text
plan_scene(visual_spec: SceneVisualSpec, canvas: CanvasSpec) -> SceneDrawing   # strokes, text runs, lengths
render_still(drawing: SceneDrawing, canvas) -> PngBytes
render_segment(drawing, timing: TimingPlan, cues: SubtitleCues, canvas, encoder: EncoderSettings,
               cancel_token, progress_cb) -> VideoSegmentRef
render_attribution(attribution: Attribution, canvas, encoder) -> VideoSegmentRef
engine_fingerprint() -> str    # renderer version + asset/font hashes
```

`TimingPlan` is computed by pure domain code (`domain/timing.py`) from the drawing's stroke lengths
and the measured audio timings, so the engine only executes a plan and makes no timing decisions.

## EncoderPort (FFmpeg)

```text
open_segment_writer(width, height, fps, settings) -> FrameSink    # raw RGBA frames in, H.264 out
concat_and_mux(segments: list[VideoSegmentRef], audio: WavRef, out: AacSettings) -> Mp4Ref
probe(mp4: BlobRef) -> MediaInfo { width, height, fps, vcodec, acodec, duration_s }
```

## Storage ports

```text
ProjectRepository, ArtifactRepository (versioned: get_current, get_version, save_new_version),
ApprovalRepository, JobRepository (enqueue, claim_next(lane), update_progress, mark_*,
held/interrupted queries), CacheIndex (get(key), put(key, blob, meta)), BlobStore (put(bytes) -> hash,
open(hash)), ModelInstallRepository, IntakeRepository (create, get, update_state, delete; decision A1)

ModelSourcePort (pull, verify against `models.lock`, delete, download a pinned file) lets the
application layer run model setup without importing adapters (task-list issue A15).
```

SQLite + filesystem adapters; in-memory fakes for unit tests. Each repository write is one
transaction (FR-060: save after every step and edit).

## SystemProbePort

```text
check() -> SystemCheck      # RAM, disk, GPU (NVML), Ollama, FFmpeg, sidecar, load probe
```

## Clock, IdGenerator, CancelToken

Injected everywhere time, IDs or cancellation matter, so tests are deterministic.
