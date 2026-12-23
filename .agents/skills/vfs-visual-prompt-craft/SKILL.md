---
name: vfs-visual-prompt-craft
description: Build a six-part visual prompt and provider-aware artifact controls for an AI shot. Alias visual_prompt_craft.
---
# visual_prompt_craft
Read AGENTS.md and docs/lessons.md. Coordinate vfs_prompt. Reuse $vfs-references, $vfs-preflight. Keep existing v1 role envelopes. Only the coordinator writes.

Compile one positive prompt in this order: [Subject] + [Action] + [Environment] + [Camera] + [Lighting] + [Style]. The six visual fields in examples/ai-video.json are authoritative. Use the identity ledger to bind each detail to its owner. Keep one visible action and one compatible move. With a keyframe, describe the change from it instead of reimagining the layout.

- Specify direction, size and softness of key light, fill ratio, practicals, palette and time of day. Example: warm 3200 K window key from frame left, cool slate fill, muted amber highlights, stable exposure.
- List observed risks in negative only for a backend supporting a separate negative field. Use narrow terms such as duplicate prop, drifting eye mark, unreadable glyphs, extra digits, lighting flicker. For positive-only models express the desired state, e.g. one radio stays on the shelf. Never paste the negative list into the positive prompt.
- Match physical prop counts and weather to reference inventory. Compare the cleaned prompt with forbidden stale terms using production.lint. Strip unsupported controls and record the omission.
Return composed prompt, separate negatives, lock IDs, exclusions and what would falsify success in a frame.
