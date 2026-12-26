# Quality gates, playback verification and resumable production

## Review checklist
- Script: cited facts, clear causal logic, no unsupported figures. If reconstructions are not exact or based on conceptual models, label them.
- Art: enough 3D detail to explain the narrated content; distinct palette per scene. Check characters and action against narration, clothing, faces, pose, gaze, hands, expression, and lip sync when applicable.
- 3D typography: mesh faces and side walls exist; source factual figures are correct; text placed in world-space, naturally occluded; no extruded-box callout cards, leader lines or black subtitle bars. Check short lines with readable large subtitles on mobile.
- Editing: varied purposeful shots, no unwanted replay, no continuity breaks. Preserve approved shot states/timing on revisions.
- Audio: actual non-silent AAC track, human intelligibility and clear phrasing; music/foley aligned, no excessive volume.
- Output: 16:9, expected resolution, 24fps (or user override); H.264/AAC and full expected duration, no blank/duplicate frames at seams.

## Frame-exact assembly
Render numbered clips to temporary outputs, validate frame count, then atomically rename. On resume, skip only validated clips. Keep both source media and project manifests.
- `ffprobe -v error -show_streams -show_format -of json output.mp4` verifies dimensions, codecs, measured duration and frame metadata.
- `ffmpeg -v error -xerror -i output.mp4 -f null -` checks full decode.
- `python scripts/verify_video.py output.mp4 --fps 24 --duration 240 --decode` checks the packet timestamp grid, actual stream counts, duration and fully decodes. For visual-only revision `--audio-reference prior.mp4` compares the encoded audio payload hash.
- Important: MP4 edit lists and B-frame timestamps can produce a correct header frame count while playback drops a frame. If concat clips show unexpected duration or decoder drops, inspect PTS/DTS (not just frame count). Re-encode raw decoded frames at the exact declared input frame rate if necessary; decode with `-ignore_editlist 1` only when testing proves the edit list hides a real frame. If stream-copying, explicitly preserve PTS and DTS, and validate final unique presentation timestamps plus monotonic decoding timestamps. Do not set PTS equal to DTS for B-frame content.
- For an exact 24fps stream with a 1/12288 video timescale, each packet's duration is 512 ticks. A validated concat list may use explicit measured frame durations and `option ignore_editlist 1`; preserve PTS/DTS via `setts=pts=PTS:dts=DTS:duration=512` only when this exact timescale applies. Reprobe final start times, duration, frame grid and audio hash. Do not substitute these values for different frame rates/timebases.
- Create a mobile preview with H.264/AAC at a reasonable size. Distinguish native 720p/1080p from reduced 540p previews. Keep the full master.

## Review before delivery
Create a contact sheet at least one representative frame per shot and additional frames near transitions, on-screen text and action. Watch/listen as capabilities allow; report honestly which tests were performed. Correct the relevant shot, not unrelated assets. User-facing progress should show real finished segment counts/actual preview files, never planned numbers as completion. Preserve checkpoints and source projects so later revisions are targeted.
