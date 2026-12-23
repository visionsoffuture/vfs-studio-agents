---
name: vfs-video-preproduction
description: Break approved scripts into 5–10 second animatic shots for AI video, anime or animation. Alias video_preproduction.
---
# video_preproduction
Read AGENTS.md and docs/lessons.md. Coordinate vfs_writer, vfs_director. Reuse $vfs-hooks, $vfs-emotion, $vfs-blocking, $vfs-timing. Keep existing v1 role envelopes. Only the coordinator writes.

Read the approved script, locked beats, delivery ratio, fps and measured dialogue. Keep the creative A–E openings as alternatives within shot one. Do not generate five full episodes. Use existing timing and blocking skills before committing to animation.

1. Mark turns in intent. Divide each scene into 5–10 s generation units. Express all in/out points as half-open frame ranges. For 13 s try 6 + 7, never drop the last three seconds. For a locked shorter beat, plan adjacent handles and trim later. Flag impossible totals. Respect intentional shorter cuts in the edit.
2. Choose the smallest framing that still explains the action. WS establishes geography, MS shows a gesture with its owner, ECU isolates a decisive detail. Low angle conveys scale. Use a Dutch angle only for motivated imbalance. Use 35mm for room context or 85mm for a compressed portrait, with the same sensor convention. Keep the axis and eyelines.
3. Build a still animatic with scratch speech. Mark anticipation, contact, follow-through, readable hold and last pose in frames. Play once muted and once at phone size. If a line competes with a gag, move the pause or split at reaction, preserving locked wording.
4. Return the ordered shot table, hero opening, contact frames, lens/angle, duration sum, sound cue and cut motivation. Run video.py plan on the sidecar before requests. A 25 fps legacy plan stays at 25 for generation.
