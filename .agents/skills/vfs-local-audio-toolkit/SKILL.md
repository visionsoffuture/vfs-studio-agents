---
name: vfs-local-audio-toolkit
description: Local TTS and FFmpeg sidechain auto-ducking for speech over music. Alias local_tts_and_audio. ID local_audio_toolkit.
---
# local_audio_toolkit
Read AGENTS.md and docs/ai-video.md. Work with vfs_voice, vfs_sound. Reuse $vfs-record, $vfs-georgian, $vfs-foley, $vfs-mix.

Use local_video.py tts for a cached Kokoro voice matching the text language, or scratch_voice.py ka for a labeled Georgian timing read. Never auto-substitute an English model. For licensed F5-TTS use a locally installed offline environment with approved reference and matching transcript. Keep consent and samples private. Measure the exported WAV. Run local_video.py duck DIALOGUE MUSIC OUT.wav to compress the music from the speech sidechain. Inspect loudness, attack, release and intelligibility. No paid fallback.

Return a JSON v1 envelope with actual tools used, input and output, quality checks, unavailable dependencies and unresolved issues. Only the coordinator executes reviewed commands.
