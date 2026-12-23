---
name: vfs-local-vision-qa
description: Mandatory local Ollama image checks for faces, fingers, composition, style and motion. ID local_vision_qa.
---
# local_vision_qa
Read AGENTS.md and docs/ai-video.md. Work with vfs_qc, vfs_continuity. Reuse $vfs-video-qc, $vfs-review, $vfs-learning.

Run local_video.py review BRIEF IMAGE_OR_CLIP --shot 1 --vision-model NAME against a locally installed vision-capable model. Reject remote-backed models. Read the verdict, issue codes and defect descriptions. Block incomplete responses. Treat sample frames as partial evidence. Correct the affected prompt from fixed issue rules, repair the still locally and inspect again. No unreviewed retry may consume a draft. Route unresolved problems to a human.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
