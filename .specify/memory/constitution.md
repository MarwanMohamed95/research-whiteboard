# Research Whiteboard Constitution

## Core Principles

### I. Bounded, Human-Approved Product Scope

- The product converts scientific research papers into narrated whiteboard animation videos.
  Features that do not serve this purpose MUST NOT be built without a constitution amendment
  or an approved specification.
- The MVP supports English only. Arabic, right-to-left (RTL) layout, and any other language
  are explicitly out of scope for the MVP.
- A generated video MUST NOT exceed 5 minutes (300 seconds). This limit MUST be enforced by
  validation in business logic (script and storyboard stages), not only in the UI.
- The user MUST review and explicitly approve both the narration script and the storyboard
  before video generation starts. The system MUST refuse to render a video from an
  unapproved script or storyboard, and any edit to an approved artifact MUST reset its
  approval.

**Rationale**: A tight scope keeps the MVP deliverable, and mandatory human approval is the
final safeguard against AI-generated content misrepresenting a paper.

### II. Local-First and Zero-Cost

- The MVP MUST run entirely on the user's local machine.
- The MVP MUST NOT depend on paid APIs or paid cloud services, including paid LLM,
  text-to-speech, image generation, or video generation services.
- Any cloud or remote integration MUST be disabled by default and MUST require explicit
  opt-in configuration. The core pipeline MUST work end to end with all such integrations
  disabled.
- Open-source tools and models MUST be preferred, and their licenses MUST be compatible with
  the intended project distribution.
- Every third-party dependency and model with a licensing restriction (e.g. non-commercial,
  copyleft, attribution, or model-use terms) MUST be documented in the repository's
  licensing documentation before it is adopted.

**Rationale**: Users must be able to run the full product without spending money or sending
their documents to third parties, and the project must remain legally distributable.

### III. Scientific Integrity and Traceability

- The system MUST NOT invent scientific results, numbers, citations, or conclusions. Every
  factual claim in the narration script and storyboard MUST be derived from the source
  paper.
- Every research claim in generated content MUST be traceable to its location in the source
  paper (e.g. section, page, or extracted text span), and that link MUST be preserved
  through script and storyboard stages.
- All LLM-generated output MUST be parsed into typed, structured data and validated (schema,
  required fields, constraints, and source references) before any downstream use. Output
  that fails validation MUST be rejected or retried, never silently passed on.
- Claims that cannot be traced to the paper MUST be removed or flagged for the user during
  review.

**Rationale**: The product's value depends on faithfully representing research; a
convincing but fabricated explanation is worse than no explanation.

### IV. Modular, Typed, Resumable Architecture

- The system MUST be built from modules with clear separation of concerns (e.g. ingestion,
  extraction, script generation, storyboard, audio, rendering, orchestration).
- Data passed between modules MUST use typed contracts and structured formats; untyped
  ad-hoc dictionaries or free text MUST NOT cross module boundaries.
- Business logic MUST be independent of UI frameworks and rendering engines, so that either
  can be replaced without changing domain logic. UI and rendering code MUST depend on the
  domain layer, never the reverse.
- Long-running processing steps MUST be resumable: after a failure or interruption, the
  pipeline MUST continue from the last completed step instead of starting over.
- Reusable outputs MUST be cached, keyed on their inputs, and only changed assets or scenes
  MUST be regenerated when inputs change.

**Rationale**: Local processing of papers, speech, and video is slow; modularity, typed
boundaries, and incremental regeneration keep the system maintainable and fast to iterate.

### V. Tested and Observable Quality

- Important business logic MUST have automated tests. At minimum, tests MUST cover PDF
  extraction, script generation, storyboard validation, audio timing, and rendering.
- Errors MUST be handled explicitly and reported to the user with an actionable message;
  failures MUST NOT be swallowed silently.
- Each pipeline stage MUST emit useful logs (stage, input identifiers, duration, outcome,
  and error details) sufficient to diagnose failures.
- Implementation MUST proceed in small, reviewable tasks.
- Features outside the approved specification MUST NOT be implemented.

**Rationale**: A multi-stage AI pipeline fails in many places; tests and logs are the only
reliable way to know which stage broke and why.

### VI. Secure by Default

- All uploaded files MUST be validated (type, size, and structure) before processing.
- All user-supplied URLs MUST be validated, and URL extraction MUST be protected against
  server-side request forgery (SSRF), including blocking private, loopback, link-local, and
  metadata addresses and re-checking after redirects.
- SVG content MUST be sanitized (removing scripts, event handlers, and external references)
  before it is rendered.
- Secrets and local filesystem paths MUST NOT be exposed to users in the UI, error messages,
  API responses, or generated artifacts.

**Rationale**: The system ingests untrusted documents, URLs, and generated vector graphics;
each is an attack vector even on a local machine.

## Technology, Licensing and MVP Constraints

- Runtime: local execution only for the MVP; no required network services beyond fetching a
  user-supplied paper URL.
- Models and tools: open-source, locally runnable LLM, TTS, and rendering components only.
  Introducing or replacing a model, library, or engine MUST be recorded in the
  implementation plan with its license and any restrictions.
- Output limits: English-only narration and on-screen text; maximum video duration of
  5 minutes.
- Configuration: cloud integrations ship disabled; enabling one MUST be an explicit,
  documented, user-controlled setting.

## Development Workflow

- The project follows Spec-Driven Development: specification → plan → tasks →
  implementation.
- Implementation MUST NOT start before the specification, plan, and tasks for that feature
  have been reviewed.
- Work MUST be incremental. Tests MUST be run after each meaningful change, and the actual
  results (including failures) MUST be reported; results MUST NOT be assumed or overstated.
- Architecture and dependency changes MUST NOT be made silently. Any such change MUST be
  proposed, justified, and reflected in the plan before it is implemented.
- Every plan MUST pass a Constitution Check against Principles I–VI; any deviation MUST be
  recorded with its justification in the plan's complexity tracking.

## Governance

- This constitution supersedes all other project practices. Where a specification, plan, or
  task conflicts with it, the constitution prevails until it is amended.
- Amendments MUST be made through `/speckit-constitution`, documented with a Sync Impact
  Report, and reviewed before being committed.
- Versioning follows semantic versioning:
  - MAJOR: backward-incompatible removal or redefinition of a principle or governance rule.
  - MINOR: a new principle or section, or materially expanded guidance.
  - PATCH: clarifications, wording, and typo fixes with no semantic change.
- Compliance review: every specification, plan, task list, and code review MUST verify
  compliance with this constitution. Unjustified complexity or unapproved scope MUST be
  rejected.

**Version**: 1.0.0 | **Ratified**: 2026-12-14 | **Last Amended**: 2026-12-14
