---
name: vfs-audio-lipsync-pipeline
description: Coordinate AI speech, visible articulation, effects and dialogue-first mixing. Alias audio_lipsync_pipeline.
---
# audio_lipsync_pipeline
Read AGENTS.md and docs/lessons.md. Coordinate vfs_voice, vfs_sync, vfs_sound. Reuse $vfs-casting, $vfs-record, $vfs-georgian, $vfs-alignment, $vfs-timing, $vfs-lips, $vfs-foley, $vfs-mix, $vfs-silence. Keep existing v1 role envelopes. Only the coordinator writes.

Use the locked script, take rights, speaker map, image framing and timing sheet. Reserve the speech budget in the animatic, then generate the final take against the accepted motion.

1. Prefer approved TTS or a licensed actor. For voice cloning require explicit authorization, scope, consent record and a pre-approved voice ID. Keep training samples private. Missing permission blocks cloning. Scratch synthesis is for timing only.
2. Inspect face scale, occlusion, sharpness and yaw through every syllable. Use a legible mouth in frontal or three-quarter view. Off-screen lines skip lip transformation. Split turns by speaker and reject invented speech. Use timing and lips skills for first onset, closures and release. Compare at source fps after each retime.
3. Generate or select licensed Foley/SFX per physical event. Place attacks at contact, preserve room perspective. Stage Dialogue > SFX > Music for intelligibility. Duck music around speech with short ramps. Check mono, integrated loudness, peak, phone playback and intentional silence. Track levels in dB per stem. Validate actual mix by listening.
Return speaker/take and consent reference, articulation window, cue sheet, gain plan and failed checks. One visible speaking turn per automated shot. Split complex dialogue or use existing manual assembly.
