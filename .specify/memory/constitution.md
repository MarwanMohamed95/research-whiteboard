<!--
Sync Impact Report
==================
Version change: 1.0.0 → 1.1.0
Bump rationale: MINOR. Supported inputs are expanded (PDF → PDF + public HTML articles) and
traceability and security guidance is materially expanded. No principle is removed or
redefined, and no existing rule is weakened.

Modified principles (titles unchanged):
  - I. Bounded, Human-Approved Product Scope: inputs expanded to PDF documents and publicly
    accessible HTML articles; added rule that sign-in/paywalled content is out of scope.
  - III. Scientific Integrity and Traceability: "paper" → "source article"; added minimum
    source-reference contents per format (PDF: page + passage; HTML: URL + section heading +
    excerpt); added requirement to retain extracted HTML content and retrieval time.
  - V. Tested and Observable Quality: HTML article extraction added to required test areas
    (consequence of the scope change).
  - VI. Secure by Default: added URL scheme/credential validation, resolved-address SSRF
    checks, per-redirect validation with a redirect cap, fetch limits, safe HTML extraction,
    a ban on bypassing authentication, paywalls or access restrictions, mandatory robots.txt
    compliance with an explicit conservative fallback (absent → only the submitted URL and
    its direct resources; unreadable → no access), the rule that fetch permission is not
    copyright permission, and copyright/licensing rules for exported outputs (no original
    figures, images or full text; short quotes for traceability; attribution required).

Modified sections:
  - Technology, Licensing and MVP Constraints: "paper URL" → "article URL" (wording only).

Unchanged: Principles II (Local-First and Zero-Cost) and IV; English-only output; 5-minute
maximum; mandatory script and storyboard approval; Development Workflow; Governance.

Added sections: None
Removed sections: None

Templates (.specify/templates/*): no changes required. plan-template.md's Constitution Check
reads this file at runtime; spec/tasks templates contain no input-format assumptions.

Affected specifications:
  - ✅ specs/001-paper-to-whiteboard-video/spec.md — updated in the same review cycle: HTML
    inputs (User Story 5, FR-007–FR-022), per-format source references (FR-019, FR-024,
    FR-062), robots.txt fallback (FR-010), copyright and figure policy (FR-021, FR-064,
    FR-065), and matching edge cases and success criteria.

Amendment note: the robots.txt and copyright rules were folded into this same 1.1.0
amendment before it was ratified, so there is no separate version bump.

Deferred TODOs: None
-->

# Research Whiteboard Constitution

## Core Principles

### I. Bounded, Human-Approved Product Scope

- The product converts publicly accessible articles into narrated whiteboard animation
  videos. Supported inputs are PDF documents (uploaded or fetched from a public URL) and
  publicly accessible HTML web articles (e.g. Medium posts, arXiv pages, scientific blogs,
  and university websites). Features that do not serve this purpose MUST NOT be built
  without a constitution amendment or an approved specification.
- Only content that is publicly accessible without signing in or paying is in scope. Content
  behind authentication or a paywall MUST be rejected, not worked around.
- The MVP supports English only. Arabic, right-to-left (RTL) layout, and any other language
  are explicitly out of scope for the MVP.
- A generated video MUST NOT exceed 5 minutes (300 seconds). This limit MUST be enforced by
  validation in business logic (script and storyboard stages), not only in the UI.
- The user MUST review and explicitly approve both the narration script and the storyboard
  before video generation starts. The system MUST refuse to render a video from an
  unapproved script or storyboard, and any edit to an approved artifact MUST reset its
  approval.

**Rationale**: A tight scope keeps the MVP deliverable, and mandatory human approval is the
final safeguard against AI-generated content misrepresenting a source article.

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
  article.
- Every research claim in generated content MUST be traceable to its location in the source
  article, and that link MUST be preserved through script and storyboard stages. A source
  reference MUST contain, at minimum:
  - PDF documents: the page number and the relevant verbatim text passage.
  - HTML articles: the original URL, the section heading the text falls under (or the
    article title when the article has no headings), and the relevant verbatim text excerpt.
- The text a reference quotes MUST be verifiable against the content as it was extracted.
  For HTML articles the extracted content and its retrieval time MUST be retained, so
  references stay verifiable if the live page later changes or disappears.
- All LLM-generated output MUST be parsed into typed, structured data and validated (schema,
  required fields, constraints, and source references) before any downstream use. Output
  that fails validation MUST be rejected or retried, never silently passed on.
- Claims that cannot be traced to the source article MUST be removed or flagged for the user
  during review.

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
  extraction, HTML article extraction, script generation, storyboard validation, audio
  timing, and rendering.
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
- All user-supplied URLs MUST be validated before fetching: only `http` and `https` schemes are
  allowed, and URLs carrying embedded credentials MUST be rejected.
- URL fetching MUST be protected against server-side request forgery (SSRF): the resolved
  address MUST be checked, and private, loopback, link-local, multicast, and cloud metadata
  addresses MUST be blocked.
- Every redirect MUST be validated as a new request (scheme and resolved address), and the
  number of redirects MUST be capped.
- Fetching MUST enforce a timeout, a maximum download size, and an allowed set of content
  types (PDF and HTML).
- Fetched HTML MUST be treated as untrusted data: it MUST be parsed without executing scripts,
  only article text and structure MUST be extracted, and scripts, styles, iframes, forms,
  event handlers, and other active content MUST be removed before anything derived from it is
  stored or displayed.
- The system MUST NOT bypass authentication, paywalls, or other access restrictions (including
  through mirrors, cached or archived copies, or a disguised identity), and MUST NOT send user
  credentials or cookies when fetching. A source that requires sign-in or payment MUST be
  rejected with a clear message.
- Before fetching any URL from a website, the system MUST read that site's robots.txt and obey
  its directives for the product's declared user agent, and MUST identify itself honestly.
  When robots.txt cannot be used, this conservative fallback applies:
  - robots.txt confirmed absent (the site answers "not found" or "gone"): only the single
    user-submitted URL and the resources it directly references (e.g. its figure images) MAY
    be fetched, one request at a time, with no crawling or link-following.
  - robots.txt unreadable (server error, timeout, network failure, access denied, too many
    redirects, or content that cannot be parsed): treated as disallowing all access; nothing
    from that site is fetched, and the user is told to supply the article another way (e.g. by
    uploading a PDF they obtained legitimately).
- Permission to fetch is not permission to reuse. Public accessibility, an allowing
  robots.txt, or a missing robots.txt MUST NOT be treated as copyright permission.
- Copyright and licensing restrictions MUST be respected. Exported outputs MUST NOT reproduce
  the source's original figures, images, or full text; source material MAY be used only as
  reference for newly created content and as short quoted excerpts needed for traceability,
  and every exported output MUST attribute its source.
- SVG content MUST be sanitized (removing scripts, event handlers, and external references)
  before it is rendered.
- Secrets and local filesystem paths MUST NOT be exposed to users in the UI, error messages,
  API responses, or generated artifacts.

**Rationale**: The system ingests untrusted documents, URLs, web pages, and generated vector
graphics; each is an attack vector even on a local machine. Respecting access restrictions,
robots.txt, and copyright keeps the product legally and ethically usable; being able to read
a page does not mean being allowed to republish it.

## Technology, Licensing and MVP Constraints

- Runtime: local execution only for the MVP; no required network services beyond fetching a
  user-supplied article URL.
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

**Version**: 1.1.0 | **Ratified**: 2026-12-14 | **Last Amended**: 2026-12-14
