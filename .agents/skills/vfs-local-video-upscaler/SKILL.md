---
name: vfs-local-video-upscaler
description: Upscale accepted animation locally using Real-ESRGAN anime or Waifu2x. ID local_video_upscaler.
---
# local_video_upscaler
Read AGENTS.md and docs/ai-video.md. Work with vfs_editor, vfs_qc. Reuse $vfs-video-postproduction, $vfs-video-qc.

Run local_video.py enhance SOURCE NEW.mp4 --engine esrgan or waifu2x with the review brief and local model. Check the source at first, middle, contact and end. Work per shot using small tiles on low VRAM. Compare edge detail, fingers and temporal line variation after local scaling. A resize fallback must be labeled as conventional resampling. Stop for missing QA. Never purchase more pixels.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
