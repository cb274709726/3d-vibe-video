---
name: 3d-vibe-video
description: Create or revise 16:9 3D knowledge explainer videos from a narration/script using source-grounded visual references, cinematic scene direction, 3D characters and actions, native extruded typography, beat-aware editing and audio, frame-exact assembly, and playback QA. Use for 科普视频、财经科普、科技解说、Vibe知识大赏、3D信息可视化 or 3D documentary motion graphics; not for generic still images or unrequested publishing.
---

# 3D Vibe 视频 / 3D Vibe Video

Turn ideas or a supplied voice-over into a polished, intelligible 3D explainer. Build actual spatial scenes and meaningful actions, not a slideshow of icons, flat cards, or indiscriminate beat shaking.

## Defaults for this workflow

- 16:9 landscape, preferably 1920×1080 when practical; 24 fps for cinematic motion unless the brief specifies otherwise. Disclose native vs upscaled resolution.
- Mandarin narration: the creator's approved CosyVoice 3 voice when available; preserve an approved audio track. Other TTS engines are valid when selected or necessary. Lock the actual audio duration before setting shot lengths.
- Direct, large subtitles on the image, no black strip. Default size ~78–80px at a 1600×900 subtitle design canvas (~62–64px at 720p), about twice the earlier 40px style. Break into short semantic lines and check on a phone.
- Every major visual object should have a job in the narration. Refer to photographs, official product drawings, or real locations for shape, materials and color. Use distinct scene palettes; avoid uniform neon-blue technology graphics.
- Use genuine 3D scenes and **extruded text geometry**, placed on or beside the appropriate object in world coordinates. Do not use floating rectangular callout cards, leader-line labels, or decorative text that clutters the shot.
- When a named person is discussed, portray a recognizable, appropriately dressed 3D character in the relevant environment. Depict the action in the narration with intentional blocking, micro-expressions, gaze, hands and body motion; avoid substituting a generic icon or unrelated model. Label historical/news reconstructions as animated illustrations. Never fabricate what a real person said or did; use verified events, user-authorized material, or clearly fictional examples.
- Music and sound are considered during direction and mixed below intelligible narration. Use original music, appropriately licensed material or user-provided authorized project audio; never fetch, reconstruct or imitate protected recordings or melodies.

## Production gates

1. **Understand and verify.** Determine audience, runtime, narration, deliverable, visual references, and user-selected software. For educational or current-affairs scripts, verify facts with authoritative sources and preserve the evidence register. Separate facts, quotes, estimates and explanatory illustrations. Do not infer investment recommendations. If a script is supplied, do not rewrite its facts without explaining why.
2. **Lock the voice and timeline.** Generate or inspect the approved narration, listen to pronunciation, pacing, emotional contour and silence. Split at real speech boundaries; use measured WAV durations and frame boundaries, not estimated reading speed. Build the director table: each shot has start/end frames, narrated meaning, objects/people, reference links, action, lens/camera, colors/materials, text, transition, sound and QA checks.
3. **Design before rendering.** Build hero assets and reusable components. Make key views, close-ups and preview video; inspect readability, natural action and continuity. For complex hardware distinguish exact referenced structure from a labeled conceptual illustration. For a person, establish identity, clothing, body pose, eye line, physical action and environment before animation. See [visual direction](references/visual-direction.md).
4. **Choose the rendering method for the shot.** Use deterministic 3D (Blender, Three.js, Sculta, or a verified custom renderer) for geometry, accurate data, text and controlled camera moves. Use H3/Tela, when available and actually useful, for selected cinematic motion/rendering using reference frames and motion constraints; compare its output with the source and reject drift. Do not make untested compatibility or quality claims. For original text geometry, use [3D typography](references/typography.md) and the optional mesh exporter.
5. **Direct movement and transitions.** Match geometry, screen direction, scale, occlusion or camera travel across shots. Give each shot a clear action and give a meaningful detail the close-up it deserves. Match cut points and visual changes to speech and musical beats where appropriate, not arbitrary vibration. For dialogue, align eye gaze with the addressed character, preserve wardrobe/faces, avoid repeated actions, review mouth sync.
6. **Render and assemble.** Render independent, numbered clips; track actual status and resume valid clips. Use narration-driven frame boundaries. Compose in original aspect ratio, preserve approved audio (do not introduce gaps or change it accidentally), apply subtitles, sound effects and continuous background music. See [timeline and audio](references/timeline-audio.md).
7. **QA and delivery.** Verify every time-critical number, 3D text legibility and placement, identity, actions, object geometry, lighting, framing, continuity, audio content, and subtitle size. Probe exact frame count, CFR, duration and H.264/AAC; fully decode and sample frames across every shot. Inspect real preview output; fix specific failed shots before batch delivery. Follow [QA and recovery](references/qa-recovery.md). Provide full video, mobile preview when useful, evidence/asset register, director table and source/project files as requested. Never claim a tool was used or a video watched when it was not.

## Reference selection

- [Visual direction](references/visual-direction.md): shot design, character/narration action, real references, color and modeling.
- [3D typography](references/typography.md): world-space type, extrusion, materials, camera and occlusion; no callout cards.
- [Timeline and audio](references/timeline-audio.md): measured narration, exact frame allocation, BGM, sound effects and transitions.
- [QA and recovery](references/qa-recovery.md): shot-level checks, packet timestamps, edit lists, decode and resumable rendering.
- [Example director table](examples/director-table.json): fictional 30-second educational sequence, schema to adapt.
- [Scripts](scripts/): optional portable helpers; read their usage in the README. They validate/prepare specific assets, not an automatic end-to-end video model.

If a requested model or local project is already running, inspect and preserve it; do not stop unrelated services, spend credits or upload private material without authorization. Work in an independent project folder and preserve the approved baseline for comparison.
