# Contract: Visual spec, drawing and timing

**Plan**: [../plan.md](../plan.md) | **Research**: [../research.md#r6-rendering-engine](../research.md)

The storyboard describes visuals as **typed specs**, never raw SVG. The product lays them out as
sanitized vector strokes; the renderer draws them progressively.

## VisualElementSpec (tagged union)

Common fields: `id`, `kind`, `title?` (short label, written on the board).

| kind | Fields | Rules |
|---|---|---|
| `flow` (technical diagram) | `nodes[] {id, label}` 2–7, `edges[] {from, to, label?}`, `direction: lr\|tb` | Labels ≤ 32 chars |
| `cycle` (technical diagram) | `nodes[]` 3–6 | |
| `hierarchy` (technical diagram) | `root`, `children[]` (depth ≤ 3, ≤ 9 nodes) | |
| `comparison` (technical diagram) | `left {heading, points[] ≤ 4}`, `right {…}` | |
| `bar_chart` (chart) | `series[] {label, value, unit?, fact_id}` 2–8, `axis_label?` | Every value has a `fact_id` and passes the number check (FR-025, FR-038) |
| `line_chart` (chart) | `points[] {x_label, value, fact_id}` 3–12, `axis_label?` | Same |
| `key_number` (chart) | `value`, `unit?`, `caption`, `fact_id` | Same |
| `illustration` (conceptual) | `icon_id` (from library) **or** `shapes[]` (`circle`, `box`, `arrow`, `person`, `document`, `stack`…) + `labels[]` | Library icons only; no image generation (FR-042) |

Any label containing a number must carry a `fact_id` (FR-021a: labels carried over from figures
need a source reference). Text is English (NFR-010).

## SceneDrawing (output of layout, input of the renderer)

```text
SceneDrawing {
  canvas: { width, height }                 // logical 1920×1080; preview scales by 0.5
  items: [ DrawItem ]                       // in drawing order
}
DrawItem = Stroke { element_id, path (absolute SVG path data, sanitized), width, color, length_px }
         | TextRun { element_id, text, font_id, size, origin, advance_px }
         | Hatch   { element_id, strokes[] }
```

Layout rules: safe margins of 80 px; the bottom 200 px band is kept free for subtitles; text ≥ 36 px
at 1080p; at most 4 elements per scene.

## TimingPlan (pure domain function)

```text
plan_timing(drawing, audio: SceneAudio, animation, transition, rules) -> TimingPlan
```

- Scene length = lead-in (0.3 s) + narration duration + tail (0.5 s) + transition (cut 0 s,
  fade 0.6 s, board wipe 1.0 s), rounded **up** to whole frames at 30 fps.
- Drawing window: from lead-in until narration end; an element bound to a sentence
  (`with_sentence_id`) starts when that sentence starts (from `sentence_spans`).
- Ink speed = path length ÷ allotted time, clamped to 300–2,400 px/s at 1080p; text 6–25
  characters/s. If the required speed exceeds the maximum, the plan stretches drawing up to the
  narration end + 1.0 s (SC-014). If that still does not fit, the plan returns
  `density_warning`, and the job stops for that scene with an actionable message (edge case:
  simplify the scene or lengthen the narration).
- Narration is never cut: scene length ≥ narration length + tail (User Story 3 scenario 4).
- Hand: present while drawing; travels between items with eased motion (≤ 0.4 s); leaves the frame
  after 1 s idle (FR-046).

## Subtitle cue rules (pure domain function)

```text
build_cues(sentences, word_timings, rules) -> SubtitleCues
```

≤ 2 lines × ≤ 42 characters; split preferring sentence, then clause (comma, semicolon, colon), then
word boundaries; on screen ≥ 1.0 s (extended into the following gap if needed, never overlapping the
next cue); text equals narration word for word (SC-013). Global times = scene offset + local time.

## Encoding settings (fixed for benchmarks)

| | Preview | Final |
|---|---|---|
| Resolution | 960×540 | 1920×1080 |
| Frame rate | 30 fps constant | 30 fps constant |
| Video | H.264 (libx264), `yuv420p`, preset `veryfast`, CRF 26 | H.264 (libx264), `yuv420p`, High profile, preset `medium`, CRF 20 |
| Audio | AAC-LC 48 kHz stereo 128 kb/s | AAC-LC 48 kHz stereo 160 kb/s |
| Container | MP4, `+faststart` | MP4, `+faststart` |
| Subtitles | Burned in + SRT | Burned in + SRT |
