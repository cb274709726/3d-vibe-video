# Visual direction: real objects, people, spatial staging and cinematography

## Visual evidence register
For every important named object, person or location, record the source URL/file, the traits actually visible (shape, arrangement, proportions, materials, palette, attire), and the level of reconstruction accuracy. Favor official product pages, museum/institutional photographs, public documentation and user-owned reference files. These are modeling references, not generic on-screen photo stickers. For factual/documentary inserts, use [the evidence-only workflow](evidence-documentary.md). Respect media rights. Concept illustrations should not masquerade as genuine footage, actual internal engineering drawings or measured results.

## Storyboard and asset design

Before any bulk generation, apply [five-layer asset design](asset-design.md) to narrative-critical subjects: geometry, materials, micro-detail, lighting and motion linkage, with tested near/far scale and review. Do not add generic complexity; each detail must read at the intended scale.

| Voice-over mentions | Model and meaningful action | Camera / composition |
|---|---|---|
| A legislature votes | Chamber architecture from real reference; illuminate vote panel; show verified tally as 3D numbers beside the panel | Wide established space → approach the tally when spoken |
| A chip is discussed | Distinct package, heatsink, die, memory stacks, substrate, connectors; use referenced external appearance, label conceptual internal geometry | Wide product view → close-up → exploded view with stable named parts |
| A person speaks / signs / examines | Character likeness, clothing, expression, speaking/gesturing/handling the relevant prop; contextually correct environment | Establish geography → medium action → motivated close-up/reaction |
| Time changes | Calendar, stopwatch or dates; advancing only as narration warrants | Shape-match circular/rectangular motifs; reveal time scale |
| A comparison / proportion | Exact discrete quantities, side-by-side models, clearly differentiated reference and target | Stable angle long enough for comparison, aligned baselines |
| A causal mechanism | Actual components move, enter or branch out; visuals distinguish causation from correlation | Follow the physical path; one dominant action per shot |

Build in foreground/midground/background; choose details that communicate the mechanism, not random complexity. Show all important parts in different views. Model separate moving parts, store named material and movement groups. Create color palettes from the actual objects; warm wood and stone for institutions, realistic board/metal shades for electronics, differentiated data colors, neutral backgrounds for precision comparisons.

## People and actions

When narration names a person, use a visually coherent 3D portrayal rather than a generic diagram if the person's action matters. Verify likeness/era/clothing from appropriate references. Use original/referenced models and permission where required. Never infer actual private conduct; label reconstructions and dramatizations. For actual dialogue use verified quotation or approved fictional words, with transparent treatment of synthetic voices.

Storyboard verb-specific actions: hands pick up the pen, turn a page, press a button, look to a second person, or inspect a device. Define start and end poses; continue from the last state if consecutive shots show the same event. Capture eye-line and response gestures, manual contact, balance and weight, facial expressions and natural breathing. Avoid slow-motion by default; explicitly specify normal or brisk speed for needed motion. Use full-figure and medium profiles before close-ups; reserve close-ups for important expression, hands or a meaningful object. Confirm identities and clothing stay consistent. Review lip sync if the character speaks; avoid claiming a perfect clone or inventing speech.

## Camera, timing and transition grammar
Before setting keyframes, use the [rhythm plan](rhythm.md) to decide what slows down, what continues and what brings the viewer back. Animate the camera and subject separately. Compare cuts before and after the key beat. Check that textures, 3D labels and subtitles reveal the result only when intended.

- Establish with 24–35mm equivalent wide/medium; 40–55mm for natural action, 75–100mm for details. Actual framing matters more than arbitrary focal-length labels.
- Dolly, orbit and rack focus with purposeful direction. A viewer should understand what changed after the move.
- Keep eye-line and axis continuity; adjacent shots must preserve action state, not re-start a get-out-of-car action.
- Use shape matches, common trajectory, foreground occlusion, or path continuation across shots. A smooth transition connects two meaningful states, not just a filter.
- Avoid repeated palettes and static cards. One dominant action or explanatory contrast per shot; let important numbers remain readable long enough. Inspect source rather than claim a reference video was watched if access fails.

## Tool routing
Sculta/Blender/Three.js/custom OpenGL are options for precise reproducible geometry. Use the available software, not a mandatory combination. For precise geometry, data, text, controlled mechanical motion, particles and liquid-like motion, native code CGI is preferred, ideally 60fps. Use H3/Tela when complex human performance or natural environments benefit; do not re-render successful precise code CG through H3. For H3 motion and cinematic enhancement, reference initial/final frames, forbid identity and geometry drift, keep text/data in deterministic rendering. A flashy generative result is worse if it changes a legal fact, model parts or identity. Check actual media access and hardware compatibility before use.

## Mandatory visual variety and repetition review
For narrated long-form videos, audit scene families, geometry, framing, camera axis/movement, subject action and backgrounds across the entire director table, not just adjacent clips. Assign each beat a visual family, location/prop, narrative action, shot size/angle and movement; do not treat a new file, cosmetic palette, changed number or camera orbit on the same set as a new visual concept. Flag identical or near-identical scene families in the same chapter or within 60 seconds for redesign. Reuse only for a motivated comparison, established geography or deliberate callback, with a new visual state or different camera/action and an explicit rationale. For other beats, change at least two meaningful dimensions (spatial staging, dominant subject, causal action, camera geometry, visual mode), not arbitrary zoom/crop. Mix establishing, medium/action, close/detail, overhead, side/profile, tracking, macro/POV, mechanism cross-section and source-backed evidence where they serve narration. Before full render inspect a multi-chapter storyboard/contact sheet; after assembly review sampled frames and motion across every shot, cluster repeated families (including non-adjacent returns), repair redundant scenes and verify that locked voice, intentional pauses, factual evidence, subtitles and timecodes remain intact. Record exceptions and distinguish subjective visual variety review from automated similarity screening.
Plan families and differences in G0 and G2, before generating; follow [preproduction gates](preproduction-gates.md).
