# Narration, frame timeline, music and audio

## Timeline
Lock a narration file after evaluating pronunciation, intelligibility, cadence, human-like emphasis and pause timing. Use actual segment WAV durations. For a frame rate `fps`, cumulative boundaries (not independently rounded segment lengths) are:
- first frame = round(cumulative prior seconds × fps)
- end frame exclusive = round(cumulative total seconds × fps)
- frames = end − first.

Total frames must equal round(total duration × fps). Example: a 240-second video at 24fps is exactly 5760 frames. If an AI video system produces fixed-duration clips, generate with useful handles, trim or retime only within acceptable motion limits, and preserve continuity at actual speech boundaries. Use `scripts/check_timeline.py` with the example JSON as a starting point.

Include for each shot: source phrase, start/end, factual labels, asset and character references, camera, movement, scene palette, transition, sync cues, sound and QA. Save the timeline and source files with the project.

## Voice
The workflow previously compared several TTS systems and preferred CosyVoice 3 for Mandarin; use the authorized reference voice/config chosen for the current project. If unavailable, test alternatives on the same 30-second passage at comparable loudness. TTS naturalness depends on phrase segmentation, prosody, pauses, accurate pronunciation and pacing, not just filters. Listen before committing. Retain a clean narration stem and verify names, dates, fractions, financial statistics and technical terms.

## Music and sound
Use authorized local or user-supplied music, an original music track, or properly licensed assets. Preserve the user's existing creative workflow. Where available, use the Sound plugin for original music unless the project explicitly uses another composition system. Never retrieve protected music from external links or reconstruct protected hooks. A public repository must not bundle the user's project recording, BGM, reference voice, copyrighted media or credentials.
- Fit continuous BGM to total length with musical phrasing and appropriate crossfades, not disconnected short loops. Check rights before adding it.
- Match visual action/beat: cut, object transformation, camera move, light change or particle behavior when meaningful. No random shakes.
- Add foley for physical events (paper turns, subtle machinery, footsteps, click, door, impact) and environmental sound when useful; do not obscure speech.
- Prefer voice intelligibility, consistent loudness, headroom and no abrupt silence. Audition beginning, middle, transitions, ending and consequential numbers. Use objective LUFS/peak/stream checks as supplemental evidence, never a substitute for listening.
- Export H.264/AAC, preserve exact narration timing; copy the approved audio stream if the revision changes visuals only.
