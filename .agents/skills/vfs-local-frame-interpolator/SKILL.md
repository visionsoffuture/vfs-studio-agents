---
name: vfs-local-frame-interpolator
description: Use local RIFE NCNN Vulkan to raise animation fps without purchasing interpolation. ID local_frame_interpolator.
---
# local_frame_interpolator
Read AGENTS.md and docs/ai-video.md. Work with vfs_editor, vfs_qc. Reuse $vfs-motion-physics-control, $vfs-video-postproduction.

Confirm actual source fps, duration and intentional held poses. Use local_video.py rife with source fps and target 30 or 60 on one continuous clip. Use RIFE v4 with explicit output count, then mux the original audio. Where Vulkan or weights are absent, use video.py interpolate on the CPU and log the fallback. Inspect motion boundaries, crossed arms and mouth closures. Never interpolate across a hard cut.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
