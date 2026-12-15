# Third-Party Licenses

This is the project's licensing documentation (constitution Principle II; spec FR-044). Every
third-party dependency, model and bundled asset is recorded here **before** it is adopted, with any
restriction on use or redistribution.

- **Status** shows whether the license was checked against the primary source (`verified`) or must
  be confirmed when the dependency is added (`confirm at adoption`).
- **Use**: *in-process* = imported by the product; *separate process* = run as its own executable or
  service and talked to over pipes, the command line or HTTP; *downloaded at setup* = fetched only
  after user consent (NFR-001a); *dev/test only* = never shipped.
- Planning date: 2026-12-14; Phase 0 tools verified on 2026-12-15 against the PyPI and npm
  registry metadata of the version named in each row. Source of decisions:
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
| Next.js (`next`) | MIT (telemetry disabled in all scripts) | verified (npm, 16.5.1) |
| React / React DOM (`react`, `react-dom`) | MIT | verified (npm, 19.3.1) |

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
| pytest | MIT | verified (PyPI, 9.2.0) |
| pytest-httpserver | MIT | confirm at adoption |
| Hypothesis | MPL-2.0 | verified (PyPI, 6.173.3) |
| reportlab (fixture PDFs) | BSD-3-Clause | confirm at adoption |
| import-linter | BSD-2-Clause | verified (PyPI, 2.17) |
| ruff, mypy, uv (incl. its build backend `uv_build`) | MIT / MIT / MIT or Apache-2.0 | verified (PyPI: ruff 0.17.7, mypy 2.4.1, uv and uv-build 0.13.15) |
| TypeScript (`typescript`, 5.x) | Apache-2.0 | verified (npm, 5.9.3) |
| Vitest (`vitest`; npm installs its peer `vite`, MIT), Testing Library (`@testing-library/react`, `@testing-library/dom`) | MIT | verified (npm: vitest 5.1.2, vite 8.4.3, @testing-library/react 16.3.3, @testing-library/dom 10.4.2) |
| jsdom (DOM for Vitest and Testing Library) | MIT | verified (npm, 31.3.0) |
| DefinitelyTyped type packages (`@types/react`, `@types/react-dom`, `@types/node`), required by the Next.js TypeScript build | MIT | verified (npm: 19.3.4, 19.3.0, 22.20.8) |
| Playwright (`@playwright/test`) | Apache-2.0 | verified (npm, 1.66.0) |
| colorama (Windows-only dependency of pytest and click; locked in `backend/uv.lock`, not installed on Linux) | BSD-3-Clause (PyPI shows only the generic "BSD License" classifier; checked in the LICENSE file of the locked wheel) | verified (wheel, 0.4.6) |
| openapi-typescript (frontend API types from the backend OpenAPI schema; decision A12) | MIT (checked on the npm registry, version 7.13.0, 2026-12-15) | verified |

## Transitive packages with copyleft, weak-copyleft or attribution licenses (build or dev only, not shipped)

These are not declared by the project: they come in through a declared dependency. They are
recorded because their licenses are copyleft, weak copyleft (MPL) or require attribution
(CC-BY). None of them is part of the static export or of any other shipped output.
`scripts/check_licenses.py` fails if such a package is added without a row here.

| Name | License | Comes in through | Why it is not shipped | Status |
|---|---|---|---|---|
| sharp's prebuilt libvips binaries (`@img/sharp-libvips-*`, `@img/sharp-win32-*`, `@img/sharp-wasm32`) | LGPL-3.0-or-later (libvips); `@img/sharp-win32-*`: Apache-2.0 AND LGPL-3.0-or-later; `@img/sharp-wasm32`: Apache-2.0 AND LGPL-3.0-or-later AND MIT | `sharp` (Apache-2.0), an optional dependency of Next.js; npm installs only the binaries for the build machine's platform | Build machine only, and unused: images are unoptimized (`images.unoptimized` in `frontend/next.config.ts`), so sharp never runs and nothing from it is in the static export | verified (package-lock.json: sharp 0.35.6, libvips binaries 1.3.5) |
| Lightning CSS (`lightningcss`, `lightningcss-*` platform binaries) | MPL-2.0 | Vite, the peer dependency of Vitest | Test tooling only (Vitest); nothing from it is in the static export | verified (package-lock.json, 1.33.0) |
| `@vercel/og` | MPL-2.0 | Vendored inside Next.js (`next/dist/compiled/@vercel/og`), so it is not in the lockfile and the automatic check cannot see it | Used only by Open Graph image routes, which the app does not have; not in the static export | verified (installed package.json, 1.0.1) |
| `caniuse-lite` (browser support data) | CC-BY-4.0 | Next.js, which reads it while building | Build-time data only; not in the static export, so the attribution duty for redistribution does not arise | verified (package-lock.json, 1.0.30001833) |
| `pathspec` | MPL-2.0 | mypy (backend dev group) | Dev tool only (type checking) | verified (installed metadata, 1.1.1) |

## Test corpus (development and test only, decision A8)

Third-party articles used for evaluation and benchmarks are committed **only** when licensed CC-BY
or more permissively (for example PLOS, eLife, or arXiv papers under CC-BY). Each one is listed in
`backend/tests/fixtures/corpus/MANIFEST.toml` with its source URL, license, retrieval date,
attribution and sha256. That manifest is the attribution record for these files. Articles that are
not openly licensed are never committed: they are listed with `committed = false` and fetched
locally by `backend/tests/fixtures/corpus/download.py` into the git-ignored
`backend/tests/fixtures/corpus/external/`.
