---
name: vfs-local-lipsync-runner
description: Use a local MuseTalk installation for a visible speaking turn. ID local_lipsync_runner.
---
# local_lipsync_runner
Read AGENTS.md and docs/ai-video.md. Work with vfs_sync, vfs_voice. Reuse $vfs-lips, $vfs-alignment, $vfs-timing.

Confirm installed weights, interpreter, usage rights, adequate memory and visible face. Pad the approved voice to the correct onset and shot length. Run local_video.py lips with the prepared track, checking frame count, jaw edges, closure and identity. Reject hidden or tiny mouths and avoid animating offscreen speech. Do not silently switch to an online service. On failure use an approved reaction shot or request local resources.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
