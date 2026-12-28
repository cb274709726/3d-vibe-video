# Narration, frame timeline, music and audio

## Timeline
Lock a narration file after evaluating pronunciation, intelligibility, cadence, human-like emphasis and pause timing. Use actual segment WAV durations. For a frame rate `fps`, cumulative boundaries (not independently rounded segment lengths) are:
- first frame = round(cumulative prior seconds × fps)
- end frame exclusive = round(cumulative total seconds × fps)
- frames = end − first.

Total frames must equal round(total duration × fps). Example: a 240-second video at 24fps is exactly 5760 frames. If an AI video system produces fixed-duration clips, generate with useful handles, trim or retime only within acceptable motion limits, and preserve continuity at actual speech boundaries. Use `scripts/check_timeline.py` with the example JSON as a starting point.

Include for each shot: source phrase, start/end, factual labels, asset and character references, camera, movement, scene palette, transition, sync cues, sound and QA. Save the timeline and source files with the project.

Before recording or editing, place [rhythm cues](rhythm.md) at meaningful phrases or visual actions. Keep delivery instructions separate from spoken text. Use the actual recording to map these cues to frames. Preserve locked narration and sync. For a silent deliverable, keep the sound and voice fields explicit about silence and use the approved visual duration.

## Voice
The workflow previously compared several TTS systems and preferred CosyVoice 3 for Mandarin; use the authorized reference voice/config chosen for the current project. If unavailable, test alternatives on the same 30-second passage at comparable loudness. TTS naturalness depends on phrase segmentation, prosody, pauses, accurate pronunciation and pacing, not just filters. Listen before committing. Retain a clean narration stem and verify names, dates, fractions, financial statistics and technical terms.

## Music and sound
Use authorized local or user-supplied music, an original music track, or properly licensed assets. Preserve the user's existing creative workflow. Where available, use the Sound plugin for original music unless the project explicitly uses another composition system. Never retrieve protected music from external links or reconstruct protected hooks. A public repository must not bundle the user's project recording, BGM, reference voice, copyrighted media or credentials.
- When music is requested or appropriate, fit phrases to the story. Automate selected dips, rests and returns on editable stems. Retain room tone or a motivated sound where useful. Keep continuous music when requested. Check rights before adding it.
- Match visual action/beat: cut, object transformation, camera move, light change or particle behavior when meaningful. No random shakes.
- Add foley for physical events (paper turns, subtle machinery, footsteps, click, door, impact) and environmental sound when useful; do not obscure speech.
- Preserve voice intelligibility, consistent loudness and headroom. Check planned quiet separately from accidental dropouts, clipped syllables and clicks. Audition beginning, middle, transitions, ending and consequential numbers. Use objective LUFS/peak/stream checks as supplemental evidence, never a substitute for listening.
- Export H.264 with AAC when audio is in scope. Preserve exact narration timing and copy the approved audio stream for visual-only revisions.

## Pre-render speech and caption hold
Before allocating frames and scheduling bulk render, use [the G1/G2 preflight](preproduction-gates.md): verify canonical narration and planned captions, actual voice timing, ordinary speech rate separated from intentional longer gaps, question tone, semantic pause boundaries and release. Plan exact subtitle text and timings, no missing/duplicated clauses or early answers; validate full text coverage before compositing. Review a short real sample rather than assuming duration is a substitute for voice or rhythm quality.
