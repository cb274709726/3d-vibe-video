# H3 documentary mode: real evidence, not decorative photos

Use this for financial education, science/current-affairs explainers, case studies and long narrated videos. It complements the actual spatial scene workflow; precise 3D mechanisms remain preferable where the geometry or numerical relationship is essential.

## Editorial rule

- **Narrative visual track:** H3/Tela or the selected video model depicts people, objects, locations, actions, mechanisms and hypothetical stories. Use real photographs and product/field references for accurate visual design, not as a picture-in-picture substitute for the action. For exact engineering or typography, use deterministic 3D/graphics. Label reconstructions, simulations and fictional examples clearly.
- **Evidence visual track:** actual news headlines, original corporate filings/annual reports, policy or legal texts, official releases, research pages and original figures/tables. Use genuine excerpts to substantiate a specific narrated claim. On-screen source name plus date / edition / page / figure; a source index contains the original link and timecode.
- **Do not pad density** with stock portraits, warehouses, machinery, computers, products, generic office photos, or unrelated illustrative image cutouts. The creator specifically rejected this kind of picture-in-picture. Do not use a screenshot of a generic stock-photo page to evade the distinction. Historical material counts as evidence only if it is a relevant, authenticated source document or an expressly requested archival illustration. Keep news/documents and the H3 story separate.
- Frequent evidence is desirable during fact-heavy segments, not a fixed percentage of the whole film. One excerpt per meaningful provable claim or data change, with readable dwell. Let illustrative hypotheticals, emotions and dialogue play unobstructed. Do not force a headline into every shot or extend a screenshot to satisfy a quota.

## Source-driven workflow

1. **Lock the narration and verify facts.** For each factual/numeric statement record claim, exact source, date, relevant paragraph/page/table/figure, scope, caveats and the spoken cue. Prefer primary records, the actual study rather than news summaries, and authoritative reporting for events. Distinguish claims about a company's reported savings from layoffs or causal effects. If primary source unavailable, use a verified legitimate alternate edition or source, say which; don't fake a page, bypass a challenge or claim unverifiable details.
2. **Build a timecoded evidence register before generation.** Plan source screenshot windows separately from base H3 shots. For each include start/end frame, claim, source title, original URL, exact page/figure/date, source type, actual asset file, readable Chinese editorial gloss if useful and required qualifier. Match the moment the presenter speaks the fact: do not reveal the numerical answer in advance. If the same document returns, choose the relevant excerpt rather than repeating the identical headline for filler.
3. **Capture authentic evidence.** Capture the actual public web page (headline/source/date/short pertinent excerpt), crop an original PDF to its relevant table/figure or numbered article, or use user-authorized original file pages. Preserve original values, axis, labels, legends, units, and context. Do not digitally fabricate what a publisher printed. Keep a separate, visibly editorial Chinese summary or numeric highlight; label it as such, never replace the source text with generated lookalike. Use only needed excerpts and credit provenance; don't redistribute full protected documents unnecessarily.
4. **Design the factual insert.** Use legible crop, restrained editorial layout, subtle fades or purposeful cuts. Put the source/date/page near the evidence and ensure the original heading/figure and numeric labels show clearly on phone screens. This is the limited exception to the no-flat-decorative-card rule: genuine evidence is useful, but random floating objects/labels are not. Keep the subtitle region clear; if source insert would hide a critical action, shorten, move or cut to the evidence on the next appropriate cue.
5. **Plan and generate independent narrative shots.** Lock approved natural Mandarin narration (CosyVoice 3 if selected), align to actual phrase boundaries and breath/emphasis. Build distinctive prompts with subject + meaningful action + setting + camera size/movement + material/color/light + continuity. Do not repeat camera motifs, palette, gesture or source footage simply because the current shot needs filling. Define motif callbacks only when the story's state changes. On the creator's local workflow prefer the validated Tela/H3 preset for throughput, but benchmark and pick a compatible preset per hardware. Keep exact numbers and text deterministic, not model-generated pseudo-print.
6. **Preview two representative sequences before bulk render:** a mid-film action/story beat (not just the opener) and a source-heavy beat with actual evidence and large subtitles. Check normal-speed action, pacing, source/qualifier readability and audio, including adjacent cuts. For long runs track validated clip count, actual process logs, available memory and ETA based on measured work. Save clips independently; resume only missing/failed shots, don't restart unrelated services.
7. **Layer evidence on an independently archived clean master, rather than baking generic photos into the footage.** If a source insert is revised, rebuild the overlay layer from the clean master. Lock original narration/audio, subtitle timing and all unaffected shots. Retain evidence register and source crops separately. On a visuals-only revision, copy audio without transcoding and compare encoded audio payload hash. Keep earlier approved outputs.
8. **QA and delivery.** Validate every source against the narrated statement; actual crop must support it, not merely have a relevant headline. Sample the midpoint and transitions for each screenshot and representative no-insert frames. Confirm no unwanted photos, no subtitle occlusion, expected exact frame count, timestamps and audio, full decode. Watch/listen representative sequences and neighboring shots, correct specific failures, return master plus a phone-compatible 16:9 H.264/AAC preview and source/timecode index. Segment a long mobile version on shot boundaries when needed; don't promise playback solely from file metadata.

## Reusable overlay helper

For a clean CFR 16:9 H.264/AAC master with burned-in captions, create full-canvas transparent RGBA PNGs for each genuine evidence slide. The helper below composites the transparent evidence layer in integer frame windows and preserves encoded audio. The narrative remains visible outside the slide. It depends on Pillow and FFmpeg/FFprobe; verify that the installed versions can use the concat demuxer for single PNG images.

`scripts/compose_evidence.py` requires an explicitly classified manifest rather than automatically accepting any image. The content must still be reviewed by a human/agent; an allowed type is not proof of authenticity.

Example manifest (fictional placeholders; supply your actual verified pages, real URLs and PNGs):

```json
{
  "fps": 24,
  "entries": [
    {
      "id": "annual_report_staff",
      "start_frame": 360,
      "end_frame": 516,
      "kind": "filing",
      "claim": "The company reported a change in full-time employees; not a count of AI-caused layoffs.",
      "source_title": "Company annual report",
      "source_url": "https://example.com/actual-filing",
      "source_locator": "FY2025, page 117, employee count",
      "overlay": "actual_report_overlay.png"
    }
  ]
}
```

Allowed kinds: `news`, `filing`, `official_release`, `law`, `policy`, `research`, `original_chart`, `original_table`, `source_document`. No `stock_photo`, `person`, `product`, `scene_photo` or synthetic evidence.

```bash
python scripts/compose_evidence.py clean_master.mp4 evidence.json final.mp4 --ffmpeg ffmpeg --ffprobe ffprobe --qa-dir review
python scripts/verify_video.py final.mp4 --fps 24 --duration 240 --decode --audio-reference clean_master.mp4
```

The helper validates frame bounds, non-overlap, RGBA dimensions, evidence type and metadata. It writes a separate timestamped source index and verification JSON. It tests duration, audio hash, frames and full decode; visual QA is still required. Use `--dry-run` to validate and report timing without encoding. It refuses to replace an existing master or output.

## Production lessons and acceptance bar

A long explainer tested three approaches: isolated genuine excerpts, many generic photographs for maximum frequency, and a final evidence-only hybrid. The final approved approach retained factual news/documents/research screenshots and removed ordinary photo cutouts. Use source quality and narrative relevance, not image-count or coverage statistics alone. Preserve accurate 3D mechanics when needed rather than banning 3D as a general rule. A good recurring scene is a changed outcome, not just a reused clip.

## Evidence decisions before script and render
In [G0/G2 preproduction](preproduction-gates.md) assign each fact an authentic original news/document/report/chart source at its narrative beat. Verify source-to-claim and source date; test a readable evidence-heavy segment before generating all shots. Source register and caption-safe layout are planned before TTS/visual production; actual imagery must not imply a false source. Generic object/person pictures remain narrative references only, not evidence substitutes.
