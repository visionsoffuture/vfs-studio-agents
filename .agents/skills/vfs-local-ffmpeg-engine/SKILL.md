---
name: vfs-local-ffmpeg-engine
description: Extract, trim, join, retime, rotate, mux and encode media locally. ID local_ffmpeg_engine.
---
# local_ffmpeg_engine
Read AGENTS.md and docs/ai-video.md. Work with vfs_editor, vfs_sound. Reuse $vfs-assembly, $vfs-mix, $vfs-effects, $vfs-video-postproduction.

Use local_video.py last SOURCE NEW.png to decode through the final frame. Use edit for trim/crop/rotation or a speed ramp. Use --speeds 1,0.8,1.3 for equal input intervals and tempo-matched audio. Keep dialogue outside ramps when possible. Use production.py render with the shared EDL for multiple input clips and audio stems. For a finished cut use video.py encode with master-vertical or master-wide at 25 Mbps, or meta-web at 8–10 Mbps and 30 fps. Check duration, joins, crop and lip windows after every transformation. No paid edit or Extend.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
