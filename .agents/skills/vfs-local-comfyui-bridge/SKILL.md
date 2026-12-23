---
name: vfs-local-comfyui-bridge
description: Queue reviewed offline ComfyUI graphs for Flux, SDXL, ControlNet and masked repairs. ID local_comfyui_bridge.
---
# local_comfyui_bridge
Read AGENTS.md and docs/ai-video.md. Work with vfs_prompt, vfs_continuity. Reuse $vfs-visual-consistency, $vfs-references, $vfs-identity.

Use local_video.py comfy GRAPH OUTPUT_NODE NEW.png. Accept only a locally reviewed API-format graph with installed checkpoints. Inspect all nodes, including custom ones, for remote generation or side effects. Keep ControlNet pose and inpaint mask inputs in the local ComfyUI input folder. Protect the original identity, seed and all pixels outside the repair region. Use a fresh output path. The automated repair graph may substitute VFS_PROMPT, VFS_NEGATIVE and VFS_SEED placeholders. Verify the repaired image with local vision before any draft. When unavailable, use an approved image already on disk or block.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
