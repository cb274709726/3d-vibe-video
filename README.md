# 3D Vibe Video — AI Skill for Cinematic 3D Explainer Videos | 3D Vibe 视频

**3D Vibe Video** is an Agent Skill that turns a script or voice-over into a cinematic, source-grounded **3D explainer video**: real object references, 3D characters and actions, camera direction, native extruded text, exact data visualization, speech-timed editing, narration, sound effects and QA.

It is built for AI-assisted knowledge videos, 3D motion graphics, science/technology explainers, and financial education (财经科普 / Vibe 知识大赏). It is a **production workflow**, not a generative video model, editor, or paid API. It works with the rendering and audio engines you already have.

[中文介绍](#中文介绍) · [Skill instructions](SKILL.md) · [Director-table example](examples/director-table.json) · [3D typography](references/typography.md) · [Quality verification](references/qa-recovery.md)

## Why this workflow?

| Conventional AI video problems | 3D Vibe Video workflow |
|---|---|
| Generic icons and repetitive colors | Model real objects from references; select independent scene palettes |
| Named people shown as unrelated props | Build context-specific 3D characters and animate the narrated actions |
| Flat callouts, boxes and floating labels | Native extruded 3D glyph geometry placed in actual world coordinates |
| Static images shaken to music | In-scene action, motivated camera moves, spatial/shape transitions on appropriate beats |
| Narration out of sync with fixed-length shots | Measured voice-over, cumulative frame timeline, frame-exact assembly |
| Preview looks fine but video drops a frame | Check PTS/DTS, actual decoded count, audio payload, and full playback |

## Example

For a science or economics explainer, the workflow could portray a referenced legislative chamber, render a verified vote tally as physical 3D numbers, follow a processor's layered geometry, and compare a calendar with a stopwatch. If the script discusses a person signing a document, the character's appearance, attire, expression, hands and movement should match the scene. Reconstructions are labeled as illustrations; factual figures are independently verified.

The workflow was iterated on a 4-minute, 31-shot educational video: a deterministic scene render, actual narration, camera projections, font-outline extrusion and video assembly were used to correct flat annotations and timing errors. The public skill contains reusable instructions and tested helper scripts, **not** the private project, original audio or third-party footage.

## How it works

```mermaid
flowchart LR
 A[Script and verified sources] --> B[Approved narration and exact frame timeline]
 B --> C[Storyboards and asset reference register]
 C --> D[3D objects, people, world-space typography]
 D --> E[Camera, acting and scene render]
 E --> F[Subtitles, beat-aware edit, music and foley]
 F --> G[Frame, audio and visual QA]
 G --> H[Master video and mobile preview]
 G -->|Failed shot only| D
```

## Install as an Agent Skill

For an Agent Skills-compatible coding assistant such as Codex, clone the project into the skills directory used by your client (check its documentation if your configuration differs):

```bash
git clone https://github.com/cb274709726/3d-vibe-video.git "${CODEX_HOME:-$HOME/.codex}/skills/3d-vibe-video"
```

In a compatible Claude Code installation, the typical personal skills path is:

```bash
git clone https://github.com/cb274709726/3d-vibe-video.git "$HOME/.claude/skills/3d-vibe-video"
```

Alternatively, download the repository and select `SKILL.md` in your Agent Skills-compatible client. The skills entrypoint is the root [SKILL.md](SKILL.md).

## Use it

> Use $3d-vibe-video to produce a 90-second 16:9 educational video explaining why commercial bank loans can create deposits. Verify the explanation, build referenced 3D assets, animate the mechanism, use a natural Mandarin voice, native 3D text and large subtitles, and return a preview before batch rendering.

Or: ask for a short 3D explainer, an improved director table, a character-action sequence, or a frame-exact revision of an existing authorized video. The workflow chooses tools that are actually available and appropriate.

### Recommended tools, not mandatory dependencies

- **3D modeling / deterministic scene rendering:** Blender, Three.js, Sculta or a custom OpenGL renderer. Text meshes, numeric charts and precise component behavior should be deterministic.
- **Optional generative motion:** H3/Tela or a selected video model with reference frames, only where output quality/continuity improves.
- **Narration:** CosyVoice 3 is a preferred Mandarin option in the tested workflow; approved alternate TTS/audio can be used.
- **Video editing and QA:** FFmpeg and FFprobe.
- **Music & sound effects:** original or authorized audio, composed/edited and timed to the visuals.

No specific model weight, GPU, inference API, or paid subscription is bundled or promised. Render and model availability vary by machine; measure and verify before claiming a benchmark.

## Optional helper scripts

Python 3.10+ and FFmpeg/FFprobe (for video verification). Only the OBJ exporter requires the small Python dependencies listed below.

```bash
python scripts/check_timeline.py examples/director-table.json
python -m pip install -r scripts/requirements.txt
python scripts/extrude_text.py --text "3D 文字" --font /path/to/authorized-cjk-font.ttc --font-index 2 --thickness 0.09 --output work/title.obj
python scripts/verify_video.py ./your-video.mp4 --fps 24 --duration 240 --decode
# If visuals only changed, compare the encoded audio payload:
python scripts/verify_video.py ./new-video.mp4 --fps 24 --duration 240 --audio-reference ./previous.mp4
```

The exporter creates front/back/side mesh triangles including holes from the chosen font's glyph outlines, **not** a PNG or 2D textbox. Import the OBJ into your own renderer, align it with actual geometry, apply material and light, then render. Font files and media are not redistributed.

## Documentation

- [Detailed visual direction and acting](references/visual-direction.md)
- [Native 3D typography and world-space positioning](references/typography.md)
- [Narration, audio, rhythm and timeline](references/timeline-audio.md)
- [Frame-exact editing, QA and recovery](references/qa-recovery.md)
- [Agent-readable index](llms.txt)

## FAQ

**Can it generate a full video from text alone?**  
It provides a guided pipeline and reusable checks. A compatible agent needs access to appropriate 3D render, narration and editing tools to generate video; this repo is not a hosted inference backend.

**Does it support H3 or ComfyUI?**  
H3/Tela or available generative video tools can be used as optional stages, with reference and continuity checking. There is no requirement to run an AI model when precise 3D rendering gives a better result. No model-specific integration or hardware support is claimed without tests.

**What makes the typography 3D?**  
Font contours are triangulated into front and back faces with side walls. The text is fixed in scene coordinates and rendered using the scene's perspective, light and occlusion. Flat information cards are not a substitute.

**Does it support Chinese subtitles and characters?**  
Yes, using a font that contains the necessary glyphs. The default larger subtitles target phone readability and sit directly on the video without black bars. Use approved voices and user-authorized appearance references.

**What if I need a precise 30-second or four-minute video?**  
Measure narration and use cumulative frame boundaries. At 24fps, 30 seconds is exactly 720 frames and four minutes is 5760. The verification script checks packet timestamps, decoded frame count and duration instead of trusting the title or metadata alone.

**Can I reuse music or reference footage?**  
Use music/media you have permission to use or original alternatives. The repository excludes copyrighted songs, private audio and personal media. Clearly identify model reconstructions and do not present simulated visuals as historical footage.

---

## 中文介绍

**3D Vibe 视频** 是一套面向 Codex 等 Agent Skills 兼容工具的 3D 科普视频制作 Skill。它把经过核验的文案和口播，转化为真正的三维场景、电影化运镜、原生立体文字、人物动作、动态数据可视化与完整音效。

适合科技科普、财经知识科普、科学教育、商业原理、3D知识动画、Vibe知识大赏。重点不是贴图震动、人物僵硬、卡片堆叠或全片一个色系，而是让观众直接从画面理解文案。

### 主要功能

1. 按文案逐镜拆解、核验事实与画面参考查找。
2. 按真实实物、实景设计模型、材质和独立配色；芯片等复杂物体分部件展示。
3. 人物出现时塑造3D形象、着装、对应动作、表情与眼神；历史/新闻场景标注动画示意。
4. 用真实挤出文字网格制作数字与关键词，固定合适世界坐标，保留厚度、透视和遮挡，而不是卡片或引线。
5. 将镜头切换、三维动作、光效和音乐节拍结合，加入与行为对应的声音。
6. 优先真实音频时间轴、自然普通话口播、横屏16:9、双倍大字幕（相对原40px/1600×900基准约80px），不加黑边。
7. 逐段渲染，断点续跑，审片后检查时长、帧数、声音、字幕、字形和移动端播放。

### 如何使用

```text
使用 $3d-vibe-video，把下面文案做成90秒横屏科技科普视频。
要求按真实实物建模、人物做对应动作、关键数字使用3D文字，
先生成可预览镜头，自检质量后再生成完整成片。
```

安装方式见 [Install](#install-as-an-agent-skill)。核心执行说明见 [SKILL.md](SKILL.md)，详细的 [导演规划](references/visual-direction.md)、[立体文字](references/typography.md)、[声音与时间轴](references/timeline-audio.md)、[审片质检](references/qa-recovery.md) 可按需查阅。

### 边界

这不是某个视频模型，也不是自动化“一键爆款”服务；需要 Agent 调用可用的模型、渲染器和剪辑工具。流程和辅助脚本独立于具体软件，实际适配、推理速度、分辨率、画质均以测试为准。禁止上传未获准使用的原视频、人物素材、录音、音乐、密钥或模型权重。

## Related projects

- [Viral Video Analyzer / 短视频爆款因素分析](https://github.com/cb274709726/short-video-factors) — reference-video analysis.
- [Cross-Platform Video Search & Creator Tracker / 跨平台视频检索与博主监控](https://github.com/cb274709726/cross-platform-video-research) — research and discovery workflow.

## Further reading

- [Agent Skills specification](https://agentskills.io/specification)
- [FFmpeg documentation](https://ffmpeg.org/documentation.html)
- [Blender manual](https://docs.blender.org/manual/en/latest/)
