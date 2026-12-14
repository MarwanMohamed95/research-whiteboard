# Feature Specification: Article to Whiteboard Video (MVP)

**Feature Branch**: `main` (no feature branch created; spec directory `001-paper-to-whiteboard-video`)

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Build an MVP of an AI-powered platform that converts scientific research
papers into narrated whiteboard animation videos. A user uploads a scientific research paper as a PDF
or provides a public article URL. The system extracts and analyzes the research, generates a
simplified English narration script, creates a visual storyboard, and produces a whiteboard animation
video with a realistic human hand progressively drawing diagrams and illustrations." (Full input,
including the 12-step workflow, acceptance scenario, out-of-scope list and product requirements, is
reflected in the sections below.) Input scope expanded on 2026-12-14 to any publicly accessible
article URL, PDF or HTML, per constitution v1.1.0 and the clarification below.

## Clarifications

### Session 2026-12-14

- Q: Which URLs does the MVP accept? → A: Any public URL containing an article, PDF or HTML (direct
  PDF links, arXiv and other repositories, Medium, scientific blogs, university and research
  institution sites, other public article pages). Extraction is source-agnostic with no hardcoded
  list of domains or platforms. All sources are converted into one common article form. Access
  restrictions, paywalls, sign-in requirements, robots.txt and copyright are respected, never bypassed.
- Q: May original figure images from the article appear in the video? → A: No. Original figures
  never appear in the preview or final video; they are used only as reference for creating
  simplified whiteboard-style illustrations.
- Q: What is the minimum hardware? → A: A GPU with about 8 GB of video memory and 16 GB of system
  RAM is required. Operations that do not need GPU acceleration may run on the CPU.
- Q: What happens when a site's robots.txt is missing or unreadable? → A: Conservative fallback (per
  constitution v1.1.0, Principle VI): confirmed absent → only the submitted URL and its directly
  referenced resources may be fetched; unreadable → nothing is fetched from that site. Neither case
  implies copyright permission.
- Q: Where do conceptual illustrations come from? → A: Only from a bundled library of SVG line-art
  illustrations plus simple shapes built programmatically. When no library illustration fits, the
  system composes simple labelled shapes. No image generation of any kind (local or remote) is used.
- Q: Does the system check that a quote actually supports the meaning of its sentence? → A: Yes. In
  addition to the quote-exists and number checks, the local language model checks every sourced
  statement against its quote and rates it supported, not supported or unclear. Not supported or
  unclear statements are flagged and block approval until the user fixes them or explicitly accepts
  them.
- Q: Can heavy generation steps run for several projects at the same time? → A: No. Only one heavy
  step (language model, speech generation or rendering) runs at a time across the whole application;
  others wait in a visible queue with their position, and editing and reviewing stay available in
  every project meanwhile.
- Q: How do the local AI models get onto the machine? → A: Through a one-time setup step in the
  product that lists each model with its size and license and downloads only after the user agrees,
  from fixed sources, verifying each file's checksum. After setup, everything runs offline.
- Q: Can the user regenerate a single storyboard scene with AI? → A: Yes. The user can regenerate one
  scene's visuals, its narration, or both, with an optional short instruction; all other scenes stay
  unchanged, and regenerated narration goes through the same sourcing and meaning checks.

## User Scenarios & Testing *(mandatory)*

The end-to-end MVP acceptance scenario requires User Stories 1, 2 and 3 together. Stories 4 and 5
are also in MVP scope and can be delivered and tested after the first three.

### User Story 1 - Turn an article into an approved, traceable narration script (Priority: P1)

A researcher, student or science communicator uploads a scientific paper as a PDF (or, with Story 5,
gives a public article URL). The system shows the article's metadata (title, authors, publication
date where available) and the sections it found. It then produces a structured analysis of the
research (problem, method, contributions, key findings, limitations) and a simplified English
narration script sized for the user's chosen video length. Every factual statement in the analysis
and script shows where it came from in the article. The user reads the script, edits any text,
regenerates individual sections they do not like, and explicitly approves it.

**Why this priority**: The script is the foundation of every later step and the main point where
scientific accuracy is protected. An approved, source-referenced plain-English explanation of an
article is useful on its own even before any video exists.

**Independent Test**: Upload one born-digital English PDF, confirm metadata and analysis are shown,
open the source of several claims to confirm they point to the right page and text, edit one section,
regenerate another, and approve. Delivers an approved, traceable script that can be exported as text.

**Acceptance Scenarios**:

1. **Given** a valid born-digital English PDF, **When** the user uploads it, **Then** the system shows
   the extracted title, authors (if present), publication date (if present) and page count, and lists
   which of abstract, introduction, methodology, results and conclusion were found and which were not.
2. **Given** a successfully extracted article, **When** analysis finishes, **Then** the user sees the
   research problem, proposed method, contributions, key findings and limitations, and each item
   carries at least one source reference.
3. **Given** a generated script, **When** the user selects a source reference on any claim, **Then**
   the system shows the quoted passage and its location: page number for a PDF; original URL and
   section heading for an HTML article.
4. **Given** a generated script, **When** the user regenerates one section, **Then** only that section
   changes and all other sections, including the user's manual edits, stay exactly as they were.
5. **Given** a script whose estimated narration length exceeds the chosen target or 5 minutes,
   **When** the user tries to approve it, **Then** approval is blocked and the user is told by how many
   seconds it is too long.
6. **Given** an unapproved script, **When** the user tries to start storyboard generation, **Then** the
   system refuses and explains that script approval is required.
7. **Given** an approved script, **When** the user edits any of its text, **Then** the script returns to
   "not approved" and must be approved again.
8. **Given** a generated script containing a sentence whose quote does not support its meaning,
   **When** the automatic meaning check runs, **Then** the sentence is flagged as not supported or
   unclear with the reason, and script approval is blocked until the user edits, re-sources, removes
   or explicitly accepts it.

---

### User Story 2 - Turn an approved script into an approved storyboard (Priority: P2)

After approving the script, the user generates a storyboard. The system divides the script into scenes.
Each scene shows its narration, the visual elements to be drawn (technical diagram, chart, or
conceptual illustration), the order in which they are drawn, animation instructions (for example
"draw arrow from A to B", "fade transition"), and an estimated duration. The user previews each scene
as a still sketch, edits scene content, reorders, adds and removes scenes, and explicitly approves the
storyboard.

**Why this priority**: The storyboard is the user's last chance to control what appears on screen
before the time-consuming generation of audio and video. It also enforces that diagrams show only
facts that exist in the article.

**Independent Test**: Starting from an approved script (from Story 1 or a saved test project),
generate a storyboard, reorder two scenes, delete one, add one, edit a diagram label, preview a scene,
and approve. Delivers an approved storyboard that fully describes the video.

**Acceptance Scenarios**:

1. **Given** an approved script, **When** the user generates a storyboard, **Then** every sentence of
   the approved narration appears in exactly one scene, in the original order, and each scene lists
   narration, visual elements, drawing order, animation instructions and estimated duration.
2. **Given** a generated storyboard, **When** the user opens a scene preview, **Then** the system shows
   a still image of the scene's final drawn state.
3. **Given** a storyboard, **When** the user reorders, adds, edits or removes scenes, **Then** the total
   estimated duration updates immediately and approval is blocked if it exceeds 5 minutes.
4. **Given** a technical diagram or chart in a scene, **When** it contains a number or a data label,
   **Then** that value carries a source reference to the article, and values without a valid reference
   are flagged and block approval until fixed or removed.
5. **Given** an unapproved storyboard, **When** the user tries to start asset generation or rendering,
   **Then** the system refuses and explains that storyboard approval is required.
6. **Given** a generated storyboard, **When** the user regenerates one scene's visuals, narration or
   both, with or without a short instruction, **Then** only that scene changes, every other scene
   (including manual edits) stays exactly as it was, and any regenerated narration is checked and
   flagged like generated script text.

---

### User Story 3 - Produce the narrated whiteboard video (Priority: P3)

With an approved storyboard, the user starts generation. The system creates the visual assets for each
scene, generates English narration audio for each scene on the user's own machine, measures the actual
audio length, synchronizes drawing with narration, and creates English subtitles. The user first
renders a quick lower-resolution preview, watches it, and then exports the final full-HD MP4. In the
video a realistic human hand holding a marker progressively draws each element, moving with the line
being drawn, and scenes transition smoothly. The video ends with an attribution of the source article.

**Why this priority**: This is the product's headline output. It depends on Stories 1 and 2 for its
input and on approvals for its trigger.

**Independent Test**: Using the MVP acceptance scenario: from one approved 4–6 scene storyboard,
render a preview, then export a final video and verify the output checks listed under Success
Criteria.

**Acceptance Scenarios**:

1. **Given** an approved storyboard, **When** the user requests a preview, **Then** the system produces
   a lower-resolution video of the whole storyboard with narration, subtitles and hand-drawn animation.
2. **Given** an approved storyboard, **When** the user exports the final video, **Then** the system
   produces an MP4 file at 1920x1080, 30 frames per second, H.264 video and AAC audio, no longer than
   5 minutes.
3. **Given** a scene being drawn, **When** a stroke is drawn, **Then** the hand's marker tip follows
   the end of the stroke as it appears, and the hand leaves the frame or rests when nothing is drawn.
4. **Given** generated narration for a scene, **When** its measured length differs from the scene's
   estimate, **Then** the scene's drawing time is adjusted so that drawing never ends after the scene's
   narration plus a short pause, and the scene never cuts off narration.
5. **Given** the final video, **When** it plays, **Then** English subtitles appear on screen in sync
   with the spoken narration and their text matches the narration word for word.
6. **Given** the measured total narration length would exceed 5 minutes, **When** generation reaches
   that point, **Then** the system stops before rendering and asks the user to shorten the storyboard.
7. **Given** the final video, **When** it reaches the end, **Then** an attribution card shows the
   source article's title, author(s) where known, and its source (URL or "uploaded PDF").

---

### User Story 4 - Fix one scene and resume work without starting over (Priority: P4)

The user notices one scene is wrong after watching a preview. They edit or regenerate just that scene
(its narration audio, its visuals or both) and re-export. Only that scene is rebuilt; the rest is
reused. Separately, if the user closes the application or a long step is interrupted, they reopen the
project later and continue from where they left off, with all edits and approvals intact.

**Why this priority**: Local generation is slow; rebuilding everything for one fix, or losing work on
interruption, would make the tool impractical. It builds on Story 3.

**Independent Test**: Export a 6-scene video, change scene 3's narration, re-approve, re-export, and
confirm only scene 3's audio, visuals and video segment were regenerated. Then interrupt a render,
restart the application, confirm the render is offered for resumption rather than restarted on its
own, resume it, and confirm it continues from the last completed scene.

**Acceptance Scenarios**:

1. **Given** an exported video, **When** the user changes one scene and re-exports, **Then** only that
   scene's assets, audio and video segment are regenerated and the other scenes are reused unchanged.
2. **Given** a change to an approved storyboard scene, **When** the change is saved, **Then** the
   storyboard returns to "not approved" and must be re-approved before re-export.
3. **Given** a project with an approved script and storyboard, **When** the application is closed and
   reopened, **Then** the project opens at the same step with all content, edits and approvals intact.
4. **Given** a generation or render interrupted part-way, **When** the application is reopened,
   **Then** the interrupted step does not restart on its own but is offered to the user first, ahead
   of any steps that were waiting in the queue, and **When** the user resumes it, **Then** work
   continues from the last completed step or scene rather than from the beginning.

---

### User Story 5 - Start from any public article URL (Priority: P5)

Instead of uploading a file, the user pastes the URL of any publicly accessible article: a direct PDF
link, a research repository page, a blog post, a Medium article, a university or research institution
page, or any other public article page. The system fetches it safely and respectfully, finds the main
article content regardless of which site it comes from, checks that it really is an article, and then
continues exactly as for an uploaded PDF. Pages that are inaccessible, behind a sign-in or paywall,
disallowed for automated access, or not articles are rejected with a clear explanation.

**Why this priority**: Greatly widens what users can turn into videos, but the acceptance scenario
can be met with a PDF upload, and this story carries the most security and access risk, so it is
delivered after the core pipeline.

**Independent Test**: Submit URLs from a test set covering at least 10 different websites (PDF links
and HTML articles), with no site-specific configuration, and confirm each produces the same metadata
and section view as a PDF upload. Submit a homepage, a paywalled article, a sign-in page, a
robots-disallowed page and a private-network address, and confirm each is rejected with the right
message.

**Acceptance Scenarios**:

1. **Given** a public URL that serves a PDF, **When** the user submits it, **Then** the system fetches
   the PDF and continues exactly as for an uploaded PDF, with page-based source references.
2. **Given** a public URL to an HTML article on any website, **When** the user submits it, **Then** the
   system extracts the main article text (without navigation, ads, comments or related links), the
   title, author(s) and publication date where present, figures and tables where feasible, and shows
   the same metadata and section view as for a PDF.
3. **Given** an HTML article, **When** the user opens any source reference, **Then** it shows the
   original URL, the section heading the text falls under (or the article title if there are no
   headings), and the quoted excerpt.
4. **Given** an HTML page that summarizes an article and declares a full-text PDF version, **When** it
   is extracted, **Then** the system offers the user the choice of continuing with the page or with
   the full-text PDF.
5. **Given** a URL whose page is not a meaningful article (homepage, listing or search page, error
   page, very short page), **When** the user submits it, **Then** the system explains that no article
   was found and does not create a project.
6. **Given** a page that requires sign-in or payment, or shows only a teaser behind a subscription
   prompt, **When** the user submits it, **Then** the system rejects it, explains the content is not
   publicly accessible, and makes no attempt to get around the restriction.
7. **Given** a site whose robots.txt disallows automated access to the URL, or whose robots.txt cannot
   be read, **When** the user submits it, **Then** the system does not fetch the page, explains why,
   and suggests uploading a legitimately obtained PDF instead.
8. **Given** a URL that points to, or redirects to, a private, loopback, link-local or cloud metadata
   address, **When** the user submits it, **Then** the system refuses to fetch it and shows a clear
   message that the address is not allowed.
9. **Given** a URL that does not respond, returns an error, or returns unsupported content (e.g.
   image, video, archive), **When** the user submits it, **Then** the system shows a specific, readable
   error and no project is created.

---

### Edge Cases

#### Input and extraction (all formats)

- File is not really a PDF (wrong content behind a `.pdf` name), is corrupt, is empty, or is
  password-protected: rejected before processing with a specific message.
- PDF is larger than 50 MB or has more than 100 pages: rejected with the limit stated.
- PDF has no extractable text (scanned images only): rejected with a message that scanned PDFs are not
  supported in the MVP.
- Article is not in English (judged on the main article text, not the site's menus): user is told
  that only English articles are supported and processing does not continue.
- Article does not use standard section names (e.g. a blog post with no "Methodology"): the system
  reports which standard sections were not found and uses the article's own headings; missing sections
  are never invented.
- Figure or table extraction fails or is impossible: processing continues without it, and the user is
  told which figures or tables were not extracted.
- Article contains heavy mathematics, symbols or special characters (including formulas that a web
  page would normally render with scripts): narration presents them in spoken form and diagrams show
  them legibly; formulas that cannot be read reliably are not narrated as facts.

#### Public URLs and HTML pages

- URL is a homepage, category, tag, listing or search results page: rejected as "no article found".
- Page's main content only appears after scripts run in a browser: since scripts are never executed,
  extraction finds no article; the user is told and advised to supply the PDF or another URL.
- Page needs sign-in, shows a paywall, shows only a teaser, or shows a cookie or bot-check wall that
  hides the content: rejected as not publicly accessible; no bypass is attempted (no alternative
  mirrors, cached or archived copies, changed identity or credentials).
- Full article text is served to any anonymous visitor (e.g. a metered site still under its limit):
  treated as publicly accessible.
- Site's robots.txt disallows the URL: the page is not fetched.
- Site has no robots.txt (answers "not found" or "gone"): only the submitted URL and the figure images
  it directly references are fetched, one at a time; no other page on the site is requested.
- Site's robots.txt cannot be read (server error, timeout, access denied, too many redirects,
  unparseable content): treated as "disallow everything"; nothing is fetched from that site.
- Robots.txt allows access, or is absent: this is never taken as permission to reuse the content;
  copyright rules (FR-064, FR-065) still apply.
- Redirect chains: each redirect is checked like a new request; more than 5 redirects, or any hop to a
  disallowed address or scheme, stops the fetch.
- Server mislabels the content type (e.g. says HTML but sends a PDF): the format is decided from the
  actual content.
- HTML page larger than 10 MB, or main text longer than 60,000 words: rejected with the limit stated.
- Article spread across several pages ("page 1 of 3"): only the submitted page is used, and the user is
  warned that the article appears to continue on other pages.
- Article has no headings: source references use the article title in place of a section heading.
- Images are loaded lazily by scripts or hosted elsewhere: figures that cannot be fetched safely are
  reported as not extracted; any figure fetch follows the same safety rules as the article fetch.
- Page changes or disappears after the project is created: the project keeps using its saved copy of
  the extracted content; references stay verifiable. Re-fetching happens only if the user asks, and
  is treated as a new source version that resets approvals.
- URL contains a username or password: rejected without fetching.

#### Accuracy

- Generated output is malformed, incomplete or fails validation: it is rejected and retried a limited
  number of times, then the user sees an error for that step; invalid output is never shown as valid.
- A generated claim or number cannot be matched to the article: it is removed or visibly flagged for
  the user and blocks approval until the user removes it or links it to a valid source.
- User manually adds text with new factual claims: the claim is shown as "user-written, no source" so
  the user knowingly takes responsibility for it.
- The automatic meaning check (FR-025a) fails, times out or returns invalid output for a statement:
  the statement is rated unclear, never supported, so it is flagged and blocks approval like any
  other unclear statement; the user can retry the check.

#### Duration and timing

- Article is very short or very long: script is sized to the target duration regardless of article
  length; the 5-minute maximum is never exceeded.
- Measured narration audio is longer than the estimate: scene timing stretches to fit audio; if the
  total exceeds 5 minutes the user must shorten content before rendering.
- A scene has very short narration but many drawing elements: drawing speed increases up to a limit,
  beyond which the user is asked to simplify the scene or lengthen the narration.

#### Editing and approvals

- User deletes all scenes: storyboard cannot be approved.
- User edits the approved script after a storyboard exists: script and storyboard approvals are both
  reset; the user chooses whether to regenerate the storyboard or keep and adjust it.
- User edits a single scene after a final export: only that scene is marked as needing regeneration.

#### Interruption and resources

- Application closed, computer restarts or process crashes during generation: on reopen the project is
  intact and nothing restarts automatically. The interrupted step is listed first, ahead of any steps
  that were waiting in the queue; if the user resumes it, it continues from the last completed step
  or scene (FR-061).
- Disk is full or the output location cannot be written: generation stops with a clear message, and
  no partial file is presented as a finished video.
- User cancels a long-running step: the step stops, completed work is kept, and the project returns to
  a consistent state.
- User starts a heavy step while another one is running (in the same or another project): the new
  step is queued, not started, and the user sees its position in the queue (FR-005a).
- Application is closed with heavy steps waiting in the queue: on reopen nothing in the queue starts
  automatically. The user is shown the steps that were waiting and chooses to resume all of them (in
  their original order), some of them, or none; steps not resumed show as not started.
- Required local components (e.g. a speech voice or language model) are missing or failed checksum
  verification: the user is told which component is missing before they start the affected step,
  not part-way through, and is directed to the model setup (NFR-001a).
- User declines the model setup or has no network during it: input, extraction and editing remain
  usable; steps that need the missing models show as unavailable until setup is completed.
- Machine has no suitable GPU or less than the minimum memory: the user is told before the first
  GPU-dependent step which steps cannot run; input, extraction and editing remain usable where they
  do not need the GPU.
- GPU memory runs out during a step: the step fails cleanly with a clear message, completed work is
  kept, and the user can retry after closing other GPU-heavy applications.

#### Security

- Fetched pages, uploaded files or generated graphics contain scripts, event handlers, embedded frames,
  forms or references to external resources: these are never executed and are removed before anything
  is stored, displayed or rendered.
- Error messages never reveal secrets or local file system paths.

## Requirements *(mandatory)*

### Functional Requirements

#### Project and workflow

- **FR-001**: Users MUST be able to create a project from one article, open existing projects, and
  delete projects they no longer need.
- **FR-002**: The system MUST enforce this step order: input → extraction and article validation →
  analysis → script review and approval → storyboard review and approval → asset, audio and subtitle
  generation → preview → final export.
- **FR-003**: The system MUST NOT start storyboard generation without an approved script, and MUST
  NOT start asset generation, audio generation or rendering without an approved storyboard. These
  checks MUST hold regardless of how the step is triggered.
- **FR-004**: Any edit to an approved script or storyboard MUST reset that artifact's approval. Any
  reset of script approval MUST also reset storyboard approval.
- **FR-005**: The system MUST show the user the current status of each step (not started, queued
  with its position, running with progress, completed, failed, needs re-approval) and allow
  cancelling queued and running steps.
- **FR-005a**: Across the whole application, at most one heavy step MUST run at a time. Heavy steps
  are those that use the language model (analysis, script and storyboard generation or
  regeneration, the meaning check of FR-025a), speech generation, or rendering. Further heavy steps,
  from the same or other projects, MUST wait in a first-in, first-out queue visible to the user.
  While a heavy step runs or waits, the user MUST still be able to open, read, edit and review any
  project; editing an artifact that a queued step depends on MUST remove that step from the queue
  and tell the user. The queue MUST be saved; when the application reopens with steps still waiting,
  none MUST start automatically: the system MUST list them and let the user resume all, some or none,
  keeping their original order.

#### Article input

- **FR-006**: Users MUST be able to upload a PDF file. The system MUST verify the file is a real,
  readable, unencrypted PDF, at most 50 MB and at most 100 pages, before processing.
- **FR-007**: Users MUST be able to submit the URL of any publicly accessible article, whether it
  serves a PDF document or an HTML page. The system MUST NOT depend on a fixed list of supported
  websites or platforms; the same process MUST apply to every site.
- **FR-008**: Before and during fetching, the system MUST:
  - accept only `http` and `https` URLs and reject URLs containing a username or password;
  - check the address each host name resolves to and refuse private, loopback, link-local, multicast
    and cloud metadata addresses;
  - check every redirect in the same way and stop after 5 redirects;
  - stop any single request after 30 seconds;
  - stop downloads over the size limit (50 MB for PDFs, 10 MB for HTML pages);
  - accept only PDF and HTML content, deciding the format from the actual content rather than only
    from what the server claims.
- **FR-009**: The system MUST NOT send the user's cookies, credentials or other identity when
  fetching, and MUST NOT attempt to get around sign-in requirements, paywalls, cookie or bot-check
  walls, or other access controls (including by using mirrors, cached or archived copies, or a
  disguised identity). Pages that deny access, or whose content is replaced by a sign-in or
  subscription prompt with at most a teaser, MUST be rejected as not publicly accessible.
- **FR-010**: Before fetching anything from a website, the system MUST read that site's robots.txt and
  MUST NOT fetch any URL it disallows for the system's declared identity. The system MUST identify
  itself honestly when fetching. If robots.txt is confirmed absent ("not found" or "gone"), the system
  MAY fetch only the submitted URL and the images it directly references, one request at a time. If
  robots.txt cannot be read (server error, timeout, network failure, access denied, more than 5
  redirects, or unparseable content), the system MUST NOT fetch anything from that site. The outcome
  of this check MUST be recorded with the source and MUST NOT be treated as copyright permission.
- **FR-011**: The system MUST report every input failure with a specific, readable message that says
  what went wrong and what the user can do, distinguishing at least: unreachable, not found, timed out,
  not publicly accessible, disallowed by the site, unsupported content type, too large, no article
  found, not English, and extraction failed.

#### Extraction and the common article form

- **FR-012**: For PDFs, the system MUST extract text with page numbers and document structure (headings
  and section order).
- **FR-013**: For HTML pages, the system MUST identify the main article content without executing any
  page scripts, keep its headings, paragraphs, lists, figures with captions and tables in order, and
  discard navigation, headers and footers, advertising, comments, related-content lists, cookie
  notices and other content that is not part of the article.
- **FR-014**: For every source, the system MUST extract title, author(s), publication date and
  publisher or site name where present, and MUST show which were found and which were not.
- **FR-015**: The system MUST identify abstract, introduction, methodology, results and conclusion
  where present, MUST show which were found, and MUST otherwise use the article's own headings as its
  sections. Missing sections MUST NOT be invented.
- **FR-016**: When an HTML page is a summary or landing page that declares a full-text PDF of the same
  article (through standard embedded metadata or a clearly labelled full-text link), the system MUST
  offer the user the choice of using the page or the PDF. This MUST work the same way on every site.
- **FR-017**: Before analysis, the system MUST check that the extracted content is a meaningful
  article: at least 300 words of main text, at least 3 paragraphs of continuous prose, English, and not
  mainly links or lists of other content. Content failing the check MUST be rejected with an
  explanation (e.g. "this looks like a listing page").
- **FR-018**: The system MUST convert every source, PDF or HTML, into one common article form
  (metadata, ordered sections, content blocks, figures, tables and source locations). All later steps
  MUST use only this common form and MUST behave the same whatever the original format.
- **FR-019**: Every content block in the common article form MUST keep its source location: for PDFs,
  the page number; for HTML, the original URL, the section heading it falls under (or the article title
  when there are no headings), and its character position in the extracted article text.
- **FR-020**: The system MUST keep, inside the project, the extracted article content, the requested
  URL, the final URL after redirects and the time of retrieval, so that source references remain
  verifiable if the original page later changes or disappears. The system MUST NOT re-fetch a source
  unless the user asks; a re-fetch MUST be treated as a new source version and reset all approvals.
- **FR-021**: The system SHOULD extract figures and tables (with captions and locations) where
  technically feasible, and MUST tell the user which ones could not be extracted. Images referenced by
  an HTML article MUST be fetched under the same rules as FR-008 to FR-010, with at most 30 images of at
  most 10 MB each per article.
- **FR-021a**: Original figure images MUST NOT appear in any preview or exported video. They MAY be
  shown to the user inside the local project as reference during review, and MAY be used only as
  reference for creating new, simplified whiteboard-style diagrams, charts and illustrations. Any
  label or value carried over into a new graphic MUST carry a source reference (FR-025).
- **FR-022**: The system MUST reject sources with no extractable text (scanned PDFs, or pages whose
  content needs scripts to appear) and articles detected as not English, with a message explaining
  the MVP limitation.

#### Research understanding

- **FR-023**: The system MUST produce a structured analysis containing research problem, proposed
  method, contributions, key findings and limitations. Fields the article does not support MUST be
  shown as "not stated in the article", never filled with invented content.
- **FR-024**: Every factual item in the analysis MUST carry at least one source reference consisting
  of its source location (FR-019) and a verbatim quote from the extracted text. For PDFs the location is
  the page number; for HTML articles it is the original URL, section heading and character position.
  The system MUST verify that every quote actually exists in the saved extracted text.
- **FR-025**: Every number (values, percentages, sample sizes, dates, statistical results) appearing in
  the analysis, script or diagrams MUST appear in the source passage it references. Numbers failing
  this check MUST be flagged and MUST block approval of the artifact containing them.
- **FR-025a**: Besides checking that quotes exist (FR-024) and numbers match (FR-025), the system MUST
  automatically check, on the user's machine, that each source reference supports the meaning of the
  statement it is attached to (analysis items, script sentences and scene narration), and rate it
  supported, not supported or unclear. Statements rated not supported or unclear MUST be visibly
  flagged with the reason and MUST block approval of the artifact containing them until the user edits
  the statement, links it to a different source, removes it, or explicitly accepts it. Each explicit
  acceptance MUST be recorded with the approval it belongs to.
- **FR-026**: The system MUST NOT generate citations to works other than those cited in the article
  itself.

#### Script generation and review

- **FR-027**: Users MUST be able to choose a target video length between 30 seconds and 5 minutes
  before script generation (default: 60 seconds).
- **FR-028**: The system MUST generate an English narration script, divided into named sections, that
  explains the article in plain language suited to a non-specialist adult audience while preserving
  its scientific meaning.
- **FR-029**: Every sentence in the script that states a fact about the research MUST carry a source
  reference; connective or explanatory sentences that state no research fact are exempt.
- **FR-030**: The system MUST show the estimated spoken length of each section and of the whole
  script, and MUST block approval when the total exceeds the target length by more than 10% or exceeds
  5 minutes.
- **FR-031**: Users MUST be able to edit script text directly. Text the user writes MUST be marked as
  user-written; factual claims without a source MUST be visibly labelled as unsourced.
- **FR-032**: Users MUST be able to regenerate a single script section, optionally with a short
  instruction (e.g. "simpler", "shorter"), without changing any other section.
- **FR-033**: Users MUST be able to explicitly approve the script, and the approval MUST be recorded
  with the time it was given and the version it applies to.

#### Storyboard generation and review

- **FR-034**: The system MUST divide the approved script into scenes, each containing: narration
  text, visual elements, drawing order, animation instructions, transition to the next scene and
  estimated duration.
- **FR-035**: Every sentence of approved narration MUST be assigned to exactly one scene, in order;
  none may be dropped or duplicated.
- **FR-036**: Each visual element MUST be one of: technical diagram (e.g. flow, process, architecture),
  chart (e.g. bar or line chart of values from the article), or conceptual illustration.
- **FR-037**: Text and numerical values shown in technical diagrams and charts MUST be drawn as
  precise vector graphics (SVG), not generated pictures, so that text is legible and numbers are exact.
- **FR-038**: Data shown in charts MUST come from values in the article and carry source references.
- **FR-039**: Users MUST be able to preview each scene as a still image of its final drawn state.
- **FR-040**: Users MUST be able to edit scene narration and visual element content, reorder scenes,
  add new scenes, and remove scenes. Narration edits in the storyboard MUST follow the same sourcing
  and labelling rules as script edits.
- **FR-040a**: Users MUST be able to regenerate a single scene, choosing its visual elements, its
  narration, or both, optionally with a short instruction (e.g. "simpler diagram", "shorter"),
  without changing any other scene, including other scenes' manual edits. Regenerated narration MUST
  pass the same sourcing, number and meaning checks as generated script text (FR-024, FR-025,
  FR-025a), and regenerating a scene counts as an edit for approval purposes (FR-004).
- **FR-041**: Users MUST be able to explicitly approve the storyboard; approval MUST be blocked if any
  scene has no narration or no visual element, any value is unsourced, any statement flagged by the
  meaning check (FR-025a) is neither fixed nor accepted, or total estimated duration exceeds 5
  minutes.

#### Visual assets

- **FR-042**: Conceptual illustrations MUST come only from a bundled library of reusable hand-drawn
  style vector (SVG) line-art illustrations, made of strokes the hand can draw, or be composed from
  simple programmatic vector shapes. When no library illustration fits a concept, the system MUST
  compose simple labelled shapes instead. The system MUST NOT use image generation of any kind,
  local or remote.
- **FR-043**: All vector graphics MUST be sanitized (no scripts, event handlers or external
  references) before display or rendering.
- **FR-044**: Every bundled asset (hand, illustrations, fonts, voices) MUST have a license compatible
  with the project's distribution, recorded in the project's licensing documentation.

#### Whiteboard animation

- **FR-045**: Each scene MUST be drawn progressively on a whiteboard-style background, stroke by
  stroke, in the scene's defined drawing order.
- **FR-046**: A realistic image of a human hand holding a marker MUST appear while drawing, with the
  marker tip positioned at the current end of the stroke being drawn throughout each stroke.
- **FR-047**: The same hand asset MUST be reused across all scenes and projects.
- **FR-048**: The system MUST support at least these transitions between scenes: cut, fade, and
  board wipe (the board is cleared before the next scene).

#### Audio

- **FR-049**: The system MUST generate English narration audio for each scene separately, entirely on
  the user's machine.
- **FR-050**: The system MUST measure the actual length of each scene's audio and use it, not the
  estimate, to set the scene's final timing.
- **FR-051**: Users MUST be able to listen to each scene's audio before rendering.

#### Subtitles

- **FR-052**: The system MUST generate English subtitles whose text matches the narration word for
  word and whose timing follows the generated audio.
- **FR-053**: Subtitles MUST be shown on screen in the exported video and MUST also be exported as a
  separate standard subtitle file alongside the video.
- **FR-054**: Each subtitle cue MUST be at most 2 lines of at most 42 characters each and stay on
  screen at least 1 second.

#### Rendering and export

- **FR-055**: Users MUST be able to render a preview of the whole video at a lower resolution
  (no more than 960x540) that is faster to produce than the final render.
- **FR-056**: The final export MUST be an MP4 file at 1920x1080, 30 frames per second, with H.264 video
  and AAC audio.
- **FR-057**: The system MUST refuse to export any video longer than 5 minutes.
- **FR-058**: When a single scene changes, the system MUST regenerate only that scene's affected
  assets, audio, subtitles and video segment, and reuse all unchanged scenes.
- **FR-059**: The system MUST never present an incomplete or failed render as a finished video.

#### Persistence and resumption

- **FR-060**: The system MUST save project data after every completed step and every user edit,
  including the saved source content, analysis, script versions, storyboard, approvals, assets, audio
  and rendered segments.
- **FR-061**: After the application is closed, interrupted or crashes, reopening a project MUST
  restore it to its last saved state. An interrupted long-running step MUST NOT restart
  automatically: on reopen it MUST be listed first, ahead of the steps that were waiting in the queue
  (FR-005a), and when the user chooses to resume it, it MUST continue from the last completed unit of
  work (step or scene) rather than from the beginning.

#### Traceability, attribution and copyright

- **FR-062**: For any sourced claim in the analysis, script or storyboard, users MUST be able to open
  its source reference and see the quoted text and its location (page for PDFs; URL and section heading
  for HTML articles).
- **FR-063**: Users MUST be able to export the approved script, with its source references, as a text
  document.
- **FR-064**: Every exported video MUST end with an attribution card showing the source article's
  title, author(s) where known, and its source (URL or "uploaded PDF"); the same attribution MUST be
  included in the exported script document.
- **FR-065**: The system MUST NOT export or redistribute the original article's full text, figures or
  images; outside the user's local project, original text appears only as the short quotes used in
  source references. Public accessibility and robots.txt outcomes MUST NOT be treated as permission
  to reuse content.

### Non-Functional Requirements

- **NFR-001 (Local-first)**: All processing — extraction, analysis, script and storyboard generation,
  speech, animation and rendering — MUST run on the user's own machine. The only network access in
  normal use is fetching a user-submitted URL, its robots rules and the images it references. The
  only other network access allowed is the one-time model setup of NFR-001a. Any optional cloud
  integration MUST be off by default.
- **NFR-001a (Model setup)**: Local AI models (language model and voice) MUST be installed through a
  one-time setup step in the product. Before downloading, the setup MUST show each model's name, size
  and license and MUST download nothing until the user agrees. Models MUST be downloaded only from
  fixed sources defined in the product, and each file MUST be verified against a known checksum; a
  file that fails verification MUST be discarded and reported. An interrupted setup MUST be resumable
  without re-downloading completed files. After setup, the product MUST work with no network access
  except fetching user-submitted URLs.
- **NFR-002 (Zero cost)**: The MVP MUST NOT require any paid service, subscription or API key.
- **NFR-003 (Privacy)**: Uploaded files, fetched articles and generated content MUST NOT leave the
  user's machine.
- **NFR-004 (Reliability)**: A failure in one scene MUST NOT corrupt other scenes or earlier approved
  work; the user can retry the failed part alone.
- **NFR-005 (Responsiveness)**: Under the benchmark conditions (see Success Criteria), editing,
  reordering, approving and opening projects MUST respond within 1 second. Long-running steps MUST
  show progress at least every 5 seconds.
- **NFR-006 (Diagnosability)**: Every processing step MUST record what it did, how long it took and
  why it failed, in logs the user can attach to a bug report without exposing secrets.
- **NFR-007 (Security)**: Uploaded files, URLs, fetched pages and graphics MUST be validated or
  sanitized as defined in FR-006, FR-008, FR-013 and FR-043; messages shown to users MUST NOT contain
  secrets or local file paths.
- **NFR-008 (Source independence)**: Supporting a new website MUST NOT require any change to the
  product; extraction quality is measured across many sites (see SC-005).
- **NFR-009 (Respectful access)**: The system MUST make at most one request at a time to any one
  website and only the requests needed for the submitted article (the page, its robots rules, and its
  figure images).
- **NFR-010 (Language)**: All generated narration, on-screen text and subtitles MUST be English. The
  user interface is English and left-to-right only.
- **NFR-011 (Hardware)**: The MVP MUST run on the baseline machine: a dedicated GPU with at least
  about 8 GB of video memory supported by the chosen local AI components, 16 GB of system RAM, a
  modern 8-core CPU, and at least 30 GB of free disk space. Operations that do not need GPU
  acceleration MAY run on the CPU. The system MUST check the machine before the first GPU-dependent
  step and, if it is below the minimum, tell the user which steps cannot run rather than failing
  part-way.

### Key Entities

- **Project**: One article's journey from input to video. Holds current step, status of each step,
  chosen target length, and links to all artifacts below.
- **Source**: Where the article came from: uploaded file, or requested URL plus final URL after
  redirects; detected format (PDF or HTML); retrieval time; results of the access and robots checks;
  and a version number that increases on each user-requested re-fetch.
- **Article**: The common form every source is converted into: metadata (title, authors, publication
  date, publisher or site), language, ordered sections (standard section type where recognized, the
  article's own heading otherwise), content blocks, figures, tables, and the result of the
  meaningful-article check. All later steps read only this.
- **Content Block**: A heading, paragraph, list item, caption or table cell, with its text and source
  location.
- **Source Location**: Where a piece of text sits in the original: page number (PDF), or original URL,
  section heading and character position (HTML).
- **Figure / Table**: An extracted figure or table with caption, source location and (for tables)
  values.
- **Source Reference**: A source location plus the verbatim quoted text, verified against the saved
  article, and a support rating (supported, not supported, unclear, or accepted by the user) for the
  statement it is attached to. Shared by analysis items, script sentences, scene narration and diagram
  values.
- **Research Analysis**: Problem, method, contributions, key findings and limitations, each item with
  source references or a "not stated in the article" marker.
- **Narration Script**: Versioned list of sections, each with sentences, source references,
  user-written markers and estimated duration. Has an approval state.
- **Approval**: Record that a specific version of the script or storyboard was approved, and when,
  including any flagged statements the user explicitly accepted (FR-025a); invalidated by any edit.
- **Storyboard**: Ordered list of scenes derived from one approved script version, with total
  estimated duration and an approval state.
- **Scene**: Narration text, visual elements, drawing order, animation instructions, transition,
  estimated duration and (after audio generation) measured duration.
- **Visual Element / Asset**: A technical diagram, chart or conceptual illustration, with its vector
  content and, for diagrams and charts, the source references for every label and value.
- **Narration Audio Clip**: Per-scene English speech with measured duration.
- **Subtitle Track**: Timed cues for the whole video derived from narration and audio timing.
- **Attribution**: Title, author(s) and source shown at the end of the video and in exported scripts.
- **Render**: A preview or final video, with resolution, duration, status, and the list of scene
  segments it was built from.

## Success Criteria *(mandatory)*

### Benchmark Conditions

All time-based criteria (SC-015, SC-018 to SC-021) and NFR-005 are measured under these
conditions, and are re-measured whenever any of them changes:

- **Hardware**: The baseline machine from NFR-011 (dedicated GPU with about 8 GB video memory,
  16 GB RAM, modern 8-core CPU, solid-state disk with at least 30 GB free), with no other
  GPU-intensive application running.
- **Articles**:
  - Benchmark PDF: a born-digital English research paper of 10–12 pages, about 6,000–8,000 words,
    with 4–6 figures and 1–3 tables.
  - Benchmark HTML article: a public English article of about 3,000–5,000 words with 2–4 figures,
    from a site that responds normally (network time is excluded from processing times).
- **Model configuration**: The product's default local language model and default English voice,
  with model name, size and precision fixed in the implementation plan; models already downloaded
  and installed; time to load models into memory included in the measured step.
- **Video and rendering settings**: Target length 60 seconds; storyboard of 6 scenes containing
  2 technical diagrams, 1 chart and 3 conceptual illustrations; preview at 960x540, 30 frames per
  second; final export at 1920x1080, 30 frames per second, H.264/AAC at the product's default
  quality setting.

### Measurable Outcomes

#### End-to-end

- **SC-001**: Using one born-digital English PDF, a user completes the MVP acceptance scenario —
  upload, approve script, approve a 4–6 scene storyboard, export — and receives a 30–60 second video
  that contains a progressively drawing hand, at least two technical diagrams, at least one conceptual
  illustration, English narration and English subtitles.
- **SC-002**: The same scenario, started from the URL of a public HTML article, produces a video
  meeting the same checks, and its source references show URL, section heading and quoted excerpt.

#### Accuracy and traceability

- **SC-003**: On a test set of at least 10 articles (at least 5 PDFs and 5 HTML articles), 100% of
  source references in approved scripts point to a quote that exists at the stated location, and 0
  numbers appear in scripts or diagrams that are not present in their referenced passage.
- **SC-004**: On the same test set, a subject-matter reviewer finds no factual claim in any generated
  script that contradicts or is absent from the article in at least 9 of 10 articles, and every flagged
  claim was visibly marked before approval.
- **SC-004a**: On the same test set, every sourced statement in an approved script or storyboard is
  either rated supported by the automatic meaning check (FR-025a) or carries a recorded user
  acceptance; and on a seeded set of at least 20 statements whose quote does not support them, at
  least 80% are rated not supported or unclear.

#### Extraction

- **SC-005**: On a test set of 20 public HTML articles from at least 10 different websites (including
  a research repository, a blogging platform, a scientific blog and a university site), with no
  site-specific configuration: the title is correct for at least 90%; at least 90% of the article's body
  paragraphs are captured with no more than 5% non-article text (menus, ads, comments) in at least 85%
  of articles; author and publication date are correct for at least 80% of articles that show them.
- **SC-006**: For a test set of 20 born-digital PDFs, title and abstract are correctly identified for
  at least 90%, and the presence or absence of each standard section is correctly reported for at
  least 80%.
- **SC-007**: 100% of a test set of 10 non-article pages (homepages, listing, search, error and very
  short pages) are rejected as "no article found".

#### Access and safety

- **SC-008**: At least 90% of a test set of 10 sign-in or paywalled pages are rejected as not publicly
  accessible, any that are not detected are still stopped by the meaningful-article check, and in 0
  cases is content obtained by getting around an access restriction.
- **SC-009**: In a robots.txt test set, 100% of URLs that robots.txt disallows and 100% of URLs on sites
  whose robots.txt cannot be read are not fetched, and for sites with no robots.txt, no request is made
  other than the submitted URL and its images.
- **SC-010**: 100% of a defined set of invalid inputs (non-PDF file, corrupt, encrypted, oversized,
  scanned, non-English, unsupported content type, URL with embedded credentials, private-network URL,
  redirect to private network, too many redirects, unreachable URL, script-only page) are rejected with
  a specific message, without crashing and without showing local file paths.

#### Output quality

- **SC-011**: 100% of exported videos are 1920x1080, 30 frames per second, H.264/AAC, play in
  standard media players without errors, are no longer than 5 minutes, and end with the source
  attribution.
- **SC-012**: Final video length is within ±15% of the user's chosen target length.
- **SC-013**: Subtitle cues start within 0.25 seconds of the corresponding spoken words, and subtitle
  text matches the narration word for word in 100% of cues.
- **SC-014**: In 100% of scenes, drawing finishes no later than 1 second after that scene's narration
  ends, and narration is never cut off.

#### Iteration, resumption and usability

- **SC-015**: Under the benchmark conditions, after changing one scene, re-export takes no more than
  35% of the time of the original full export, and the 5 unchanged scenes are reused without
  regeneration.
- **SC-016**: After a forced interruption at any step, 100% of previously approved content and user
  edits are present on reopening, and resumed generation does not redo completed scenes.
- **SC-017**: A first-time user completes the acceptance scenario with no more than 20 minutes of
  their own active time (reading, editing, approving), excluding machine processing time.
- **SC-018**: Under the benchmark conditions, the benchmark PDF goes from upload to a generated script
  ready for review within 10 minutes, and the benchmark HTML article from URL submission to the
  metadata view within 1 minute.
- **SC-019**: Under the benchmark conditions, a storyboard is generated within 5 minutes of script
  approval.
- **SC-020**: Under the benchmark conditions, the 60-second preview, including asset, audio and
  subtitle generation, is ready within 5 minutes of storyboard approval.
- **SC-021**: Under the benchmark conditions, the final 60-second export is ready within 20 minutes of
  the export request (reusing assets and audio from the preview).
- **SC-022**: 100% of exported videos and previews in the test sets contain no original figure image
  from the source article.

## Assumptions

- **Users**: A single user per installation (researchers, students, science communicators) working
  in English. No accounts, sign-in, sharing or multi-user access.
- **Interface**: The user works through a local graphical interface on their own computer; the exact
  form (browser-based or desktop) is a planning decision.
- **Supported sources**: Born-digital PDFs with selectable text (uploaded or from a URL), and HTML
  article pages whose main text is present in the page as delivered to an anonymous visitor. Scanned
  PDFs (needing text recognition) and pages that only show content after running scripts are out of
  scope for the MVP.
- **Limits**: PDFs at most 50 MB and 100 pages; HTML pages at most 10 MB and 60,000 words of main
  text; at most 30 figure images of 10 MB each per article; one article per project; only the
  submitted page of a multi-page article.
- **Meaningful article**: At least 300 words and 3 paragraphs of continuous English prose in the main
  content.
- **Robots.txt**: Checked for the product's own declared identity, with the conservative fallback in
  FR-010 (absent → only the submitted URL and its images; unreadable → nothing fetched). This is
  stricter than the common convention of treating any missing or erroring robots.txt as "allow".
- **Copyright**: The video is a newly created narrated explanation that credits its source. Original
  text, figures and images are kept only inside the local project for traceability and reference and
  are never exported. Fetch permission is never treated as reuse permission.
- **Target audience of narration**: Non-specialist adults; reading level suitable for a general
  science audience.
- **Duration estimates**: Spoken-length estimates assume roughly 150 words per minute until actual
  audio is measured.
- **Figures from the article**: Extracted figures and tables are used only as reference for building
  new, simplified whiteboard-style diagrams, charts and illustrations; originals never appear in the
  video (FR-021a).
- **Hand asset**: A single, realistic, properly licensed image of a hand holding a marker is bundled
  with the product; no image generation is used to create it, or any other asset (FR-042).
- **Voice**: At least one natural-sounding English voice is available locally; voice selection beyond
  that is out of scope.
- **Baseline hardware**: As defined in NFR-011. Which GPU makes and drivers are supported depends on
  the local AI components chosen during planning and will be documented there. The 30 GB disk figure
  covers local models, voices and project data for a few projects.
- **Out of scope for the MVP**: Arabic and right-to-left text; other languages; user accounts and
  multi-tenancy; payments and subscriptions; cloud deployment; paid AI APIs; collaborative editing;
  advanced video editing (timeline editing, custom music, effects); social media publishing; text
  recognition for scanned PDFs; running page scripts to render content; following multi-page articles;
  any access to content behind sign-in or paywalls.
- **Dependencies**: Locally runnable, freely licensed components for language understanding, article
  extraction, speech and video encoding must exist for the target hardware; the specific components
  are chosen during planning and documented with their licenses. Their download sources, sizes and
  checksums for the one-time model setup (NFR-001a) are also fixed in the plan.
