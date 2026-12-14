# Third-Party Licenses

This is the project's licensing documentation (constitution Principle II; spec FR-044). Every
third-party dependency, model and bundled asset is recorded here **before** it is adopted, with any
restriction on use or redistribution.

- **Status** shows whether the license was checked against the primary source (`verified`) or must
  be confirmed when the dependency is added (`confirm at adoption`).
- **Use**: *in-process* = imported by the product; *separate process* = run as its own executable or
  service and talked to over pipes, the command line or HTTP; *downloaded at setup* = fetched only
  after user consent (NFR-001a); *dev/test only* = never shipped.
- Planning date: 2026-12-14. Source of decisions:
  [specs/001-paper-to-whiteboard-video/research.md](specs/001-paper-to-whiteboard-video/research.md).

## Project license

**Not yet decided.** Recommendation: Apache-2.0 for the product, with the Piper sidecar
(`tts-sidecar/`) under GPL-3.0-or-later because it imports Piper. No GPL or AGPL code is loaded into
the product's own process, so either choice remains possible.

## Models and voices (downloaded at setup)

| Name | License | Restrictions | Status |
|---|---|---|---|
| Qwen3-8B, Ollama tag `qwen3:8b-q4_K_M` | Apache-2.0 | Keep license notice | verified |
| Piper voice `en_US-ljspeech-high` (rhasspy/piper-voices) | Dataset: LJ Speech, public domain; repository metadata: MIT | None known | verified |

**Rejected**: Piper `en_US-lessac-*` voices (Blizzard 2013 research licence: no commercial use, no
redistribution); Qwen2.5-3B (Qwen Research License, non-commercial); MMS alignment weights
(CC-BY-NC); fastText `lid.176` (CC-BY-SA 3.0).

## Separate processes and system tools

| Name | License | Restrictions | Status |
|---|---|---|---|
| Ollama | MIT | — | confirm at adoption |
| Piper TTS (OHF-Voice/piper1-gpl) v1.9.1, incl. `piper-tts[alignment]` | GPL-3.0 | Copyleft: kept in the separate `tts-sidecar` process; sidecar code is GPL-3.0-or-later | verified |
| espeak-ng (bundled with Piper) | GPL-3.0-or-later | As above | confirm at adoption |
| onnxruntime / onnx (sidecar) | MIT / Apache-2.0 | — | confirm at adoption |
| FFmpeg (system package, with libx264) | LGPL-2.1-or-later; GPL-2.0-or-later when built with libx264 | Not bundled: users install it from their distribution. H.264 encoding may be subject to patent licensing in some jurisdictions | confirm at adoption |

**Rejected**: Remotion (Remotion License: free only for individuals and companies of up to 3 people);
PyMuPDF (AGPL-3.0); original rhasspy/piper (archived and unmaintained).

## In-process libraries (backend)

| Name | License | Status |
|---|---|---|
| FastAPI | MIT | confirm at adoption |
| Starlette | BSD-3-Clause | confirm at adoption |
| Uvicorn | BSD-3-Clause | confirm at adoption |
| Pydantic | MIT | confirm at adoption |
| SQLAlchemy / Alembic | MIT / MIT | confirm at adoption |
| httpx / httpcore | BSD-3-Clause | confirm at adoption |
| Protego (robots.txt) | BSD-3-Clause | confirm at adoption |
| trafilatura (≥ 1.8.0) and its dependencies (lxml, htmldate, courlan, justext, charset-normalizer) | Apache-2.0 (GPL before 1.8.0); BSD/Apache/MIT deps | trafilatura verified; deps confirm at adoption |
| pdfplumber / pdfminer.six | MIT / MIT | confirm at adoption |
| pypdf | BSD-3-Clause | confirm at adoption |
| pypdfium2 (PDFium) | Apache-2.0 or BSD-3-Clause (PDFium: BSD-3/Apache-2.0) | confirm at adoption |
| lingua-language-detector | Apache-2.0 | confirm at adoption |
| pysbd | MIT | confirm at adoption |
| skia-python (Skia) | BSD-3-Clause (Skia: BSD-style, verified) | wrapper: confirm at adoption |
| svgelements | MIT | confirm at adoption |
| defusedxml | PSF-2.0 | confirm at adoption |
| Pillow | MIT-CMU (HPND) | confirm at adoption |
| nvidia-ml-py | BSD-3-Clause | confirm at adoption |
| psutil | BSD-3-Clause | confirm at adoption |
| python-multipart | Apache-2.0 | confirm at adoption |

## Frontend (build time; static output shipped)

| Name | License | Status |
|---|---|---|
| Next.js | MIT (telemetry disabled in all scripts) | confirm at adoption |
| React / React DOM | MIT | confirm at adoption |

## Bundled assets

| Asset | License | Restrictions | Status |
|---|---|---|---|
| Tabler Icons (curated subset, conceptual illustrations) | MIT | Keep notice | confirm at adoption |
| Kalam font (board handwriting) | SIL OFL 1.1 | Font may not be sold on its own; keep notice | confirm at adoption |
| Atkinson Hyperlegible font (subtitles) | SIL OFL 1.1 | As above | confirm at adoption |
| Hand holding a marker (photo, PNG with alpha) | Owned by the project (to be created or commissioned); planned CC0 or project license | Must not be stock imagery with redistribution limits | **pending: asset not yet created** |

## Development and test only (not shipped)

| Name | License | Status |
|---|---|---|
| pytest, pytest-httpserver | MIT | confirm at adoption |
| Hypothesis | MPL-2.0 | confirm at adoption |
| reportlab (fixture PDFs) | BSD-3-Clause | confirm at adoption |
| import-linter | BSD-2-Clause | confirm at adoption |
| ruff, mypy, uv | MIT / MIT / MIT or Apache-2.0 | confirm at adoption |
| Vitest, Testing Library | MIT | confirm at adoption |
| Playwright | Apache-2.0 | confirm at adoption |
| openapi-typescript (frontend API types from the backend OpenAPI schema; decision A12) | MIT (checked on the npm registry, version 7.13.0, 2026-12-15) | verified |

## Test corpus (development and test only, decision A8)

Third-party articles used for evaluation and benchmarks are committed **only** when licensed CC-BY
or more permissively (for example PLOS, eLife, or arXiv papers under CC-BY). Each one is listed in
`backend/tests/fixtures/corpus/MANIFEST.toml` with its source URL, license, retrieval date,
attribution and sha256. That manifest is the attribution record for these files. Articles that are
not openly licensed are never committed: they are listed with `committed = false` and fetched
locally by `backend/tests/fixtures/corpus/download.py` into the git-ignored
`backend/tests/fixtures/corpus/external/`.
