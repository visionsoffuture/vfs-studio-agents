---
name: vfs-video-postproduction
description: Finish generated footage and export H.264/AAC master or Meta web delivery. Alias video_postproduction.
---
# video_postproduction
Read AGENTS.md and docs/lessons.md. Coordinate vfs_editor, vfs_captions, vfs_sound. Reuse $vfs-assembly, $vfs-repair, $vfs-effects, $vfs-subtitles, $vfs-typography, $vfs-mix. Keep existing v1 role envelopes. Only the coordinator writes.

Keep original motion and the high-quality edit. Use assembly and captions before export. Review cuts at full speed, retime before final mouth alignment, and re-spot Foley after speed ramps.

1. Mark speed ramp start, apex and recovery on action. Preserve dialogue duration. At a VFX composite check tracking, matte fringe, grain, color space, black levels and shadows. For AI upscaling to 1080p/4K use a trusted separate approved model on a sample first. Compare facial detail, edge ringing and line flicker against source. Ordinary FFmpeg scaling is not AI upscaling.
2. For frame interpolation to 24/30/60 fps, separate shots first. Inspect fast hands, crossing silhouettes and occlusions. Preserve intentional anime holds. Use video.py interpolate only on a single continuous shot. Never interpolate across cuts. Recheck duration and sync. Regular delivery uses simple frame-rate conversion.
3. Use video.py encode with master-vertical or master-wide (YouTube/TikTok, 1080x1920 or 1920x1080, H.264/AAC, 25 Mbps default, 15–25+ configurable) or meta-web (Instagram/Facebook 1080x1920, 30 fps, 9 Mbps default, 8–10 allowed). Author the vertical crop before export. Default fit uses padding, never silent crop.
4. Estimate decimal MB from duration × total Mbps / 8. Report whether 15–25 MB is realistic. Platform transcoding is outside our control. Inspect final file, captions and player.
Return input, retiming/scale decisions, command, output size, frame count, duration and open visual issues.
