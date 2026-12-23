---
name: vfs-alignment
description: Prepare assisted transcription review. Use for sync tasks within VFS.
---
# Prepare assisted transcription review
Read project locks, previous handoff and docs/lessons.md. Work only on the requested material.
If Whisper or WhisperX is available locally compare its transcript with locked text. Verify language and alignment model availability. For unsupported words use waveform and manual frame markers. Review proper names and overlapped dialogue by ear.
Return transcript diff, unsupported tokens, verified timings. Include evidence paths and any unchecked spans. Use the v1 envelope when delegated. If an input or write permission is missing give the coordinator the exact next action. Never claim proposed checks ran.
