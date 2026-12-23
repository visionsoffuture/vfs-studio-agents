# Regression guide

Keep project evidence private. These are generalized observations. They are not estimates of global failure frequency.

| Symptom | Likely mechanism | Prevention and proof |
|---|---|---|
| Wrong food or tool | Multiple candidate objects on a reference sheet | Inventory the plate and references separately. Crop to a single target. Verify actual contact with it. |
| Teeth or facial mark moves to another actor | Shared descriptors or identity drift during a turn | One actor per portrait, explicit anatomical side, count and owner. Compare after occlusion and reflections. |
| Snow on a dry interior costume | Old location wording survived reuse | Rebuild from current state. Search prompt for incompatible terms including inflections. |
| Two receivers or radios | Same object appears in background and isolated reference | Budget objects by count and ensure visible cables reach the correct device. |
| A person abruptly stands | Consecutive clips start from incompatible poses | Carry end frame or show the transition. Verify gaze and feet across cut. |
| Wrong relative height | Unspecified scale or perspective | Same ground plane reference and eyeline markers. Compare head height only at equivalent depth. |
| Blackout changes sky gradually | Global generation used for a local switch | Lock plate, mask affected objects in post, check unchanged pixels outside masks. |
| Fingers slide or objects teleport | Too many actions / occlusion ambiguity | Stage approach, grip, release, separation. Compare each contact frame. |
| Duplicate or missing line | Mismatch between generated mouth motion and approved audio | Annotate visible windows before conform. Flag extra mouth cycles. Recut or retake with approval. |
| End consonant cut | Measured speech plus onset delay exceeds window | Measure real take, budget lead and tail per model pilot. Trim pauses only after listening. |
| Opening sounds dead on phones | Quiet local mix despite reasonable integrated loudness | Inspect short windows, mono and phone. Use automation on affected bed. |
| Text covers action or renders boxes | Missing glyphs or static positioning | Proof actual language, movement and crop in final player. |

For every new defect record source revision, time span, observed evidence, hypothesis, repair, regression test and reviewer locally. Never generalize a single model's delay to all voices.
 
## Engineering references
- [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html) — actual render and diagnostic engine.
- [VBench](https://github.com/Vchitect/VBench) — evaluation dimensions for manual review.
- [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) — optional shot-boundary investigation.
- [Whisper](https://github.com/openai/whisper) and [WhisperX](https://github.com/m-bain/whisperX) — optional transcript and alignment studies. No language model bundled.
- [Hook writing](https://www.youtube.com/watch?v=XYw3iAuLzHo) — observation-driven creative testing.
No third-party repo code or model weights are vendored.
