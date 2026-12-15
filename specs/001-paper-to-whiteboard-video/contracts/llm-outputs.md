# Contract: Structured language-model outputs

**Plan**: [../plan.md](../plan.md) | **Research**: [../research.md#r12-traceability-and-verification-pipeline](../research.md)

Every language-model call requests JSON constrained by one of the schemas below (passed to Ollama's
`format` parameter) and validates the result in the application layer before use (constitution
III). Prompts are versioned files (`backend/src/rwb/application/prompts/<id>.v<N>.md`); the prompt
version is part of every cache key.

**Retry policy**: on schema or rule failure, retry up to 2 times with the validation errors appended;
then the step fails with `llm_output_invalid` and nothing partial is shown as valid.

Notation: `str!` = non-empty string; `[T]1..n` = list length bounds.

## 1. FactExtraction (`extract_facts`, one call per section chunk)

```text
{ "facts": [ {
    "category": "problem"|"method"|"contribution"|"finding"|"limitation"|"other",
    "statement": str!,          // paraphrase, ≤ 40 words
    "block_id": str!,           // must be a block in this chunk
    "quote": str!               // verbatim, 8–60 words, copied from that block
  } ]0..25 }
```

Rules (deterministic, after parsing): `block_id` exists in the chunk; `quote` passes normalized exact
match (FR-024). Facts that fail are dropped (logged with the reason), not retried individually.

## 2. Analysis (`analyze`, reduce over verified facts)

Input: list of verified facts `{id, category, statement, quote}`. The model sees fact IDs, not
blocks.

```text
{ "problem":       { "status": "stated", "items": [ {"text": str!, "fact_ids": [str]1..5} ]1..3 }
                 | { "status": "not_stated" },
  "method":        same shape,
  "contributions": same shape (items 1..6),
  "key_findings":  same shape (items 1..8),
  "limitations":   same shape (items 1..5) }
```

Rules: every `fact_id` exists; `not_stated` is allowed and preferred over weak support (FR-023).

## 3. Script (`write_script`)

Input: analysis, verified facts, target word budget (from target length and calibrated wpm minus
overhead), audience rules.

```text
{ "sections": [ {
    "name": str!,
    "sentences": [ { "text": str!, "kind": "factual"|"connective", "fact_ids": [str]0..4 } ]1..20
  } ]2..8 }
```

Rules: `factual` ⇒ `fact_ids` non-empty and existing; no citation patterns unless present in the
article's reference list (FR-026); total words within ±10 % of the budget (else retry); English only.

## 4. SectionRegeneration (`rewrite_section`)

Input: target section, its neighbours (read-only, for continuity), facts, optional user
instruction (≤ 200 chars, treated as data and fenced in the prompt), section word budget.

Output: one `sections[i]` object as in §3. The application replaces only that section (FR-032).

## 5. Storyboard (`plan_storyboard`)

Input: approved script sentences with IDs and fact IDs; facts; figure captions and table values
(text only); illustration library index (icon id → keywords); visual-spec catalogue; scene count
guidance (target ÷ 10 s, clamped to 3–30).

```text
{ "scenes": [ {
    "sentence_ids": [str]1..n,                    // contiguous, in order (FR-035)
    "visual_elements": [ VisualElementSpec ]1..4, // see visual-spec.md
    "drawing_order": [element_id],
    "animation": [ { "action": "draw"|"write"|"arrow"|"highlight"|"pause",
                     "target": element_id?, "with_sentence_id": str?, "seconds": number? } ],
    "transition_out": "cut"|"fade"|"board_wipe"
  } ]1..30 }
```

Rules: the sentence partition is exact; every element ID is referenced in `drawing_order`; numeric
labels and chart values carry `fact_id`s that pass the number check (FR-025, FR-038); illustration
icon IDs exist in the library (FR-042).

## 6. SceneRegeneration (`rewrite_scene`)

Input: the scene, its neighbours (read-only), the target (`visuals` \| `narration` \| `both`),
optional instruction. Output: one scene object as in §5 (narration may be rewritten as new
sentences with `kind` and `fact_ids`, stored as `SceneSentence` items with `origin = regenerated`). Only that scene changes (FR-040a).

## 7. MeaningCheck (`check_support`, batches of ≤ 5 statements)

```text
{ "verdicts": [ { "statement_id": str!,
                  "rating": "supported"|"not_supported"|"unclear",
                  "reason": str! } ] }      // ≤ 30 words, shown to the user
```

Rules: exactly one verdict per input statement; a missing or invalid verdict, a timeout or an error
⇒ `unclear` (edge case: never `supported` by default). Temperature 0.

Statements whose references point to a content block with `has_formula = true` are **not sent** to
the model. They are rated `unclear` with the fixed reason "the source passage contains a formula
that cannot be checked reliably". The flag cannot be accepted: the user re-sources the statement to blocks without a formula,
sets it to connective, or removes it (decision A11; FR-025a). The writing prompts (§3, §4, §6) still ask for formulas in spoken form.

## Prompt-injection posture

Article text, figure captions and user instructions are untrusted. They are placed in fenced data
blocks; the schema leaves no free-form channel for actions; outputs can only reference existing IDs.
Nothing a model returns is executed, fetched or rendered as markup.
