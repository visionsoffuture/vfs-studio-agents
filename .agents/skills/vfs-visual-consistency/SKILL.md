---
name: vfs-visual-consistency
description: Lock character and environment references and first/last keyframes before I2V. Alias visual_consistency.
---
# visual_consistency
Read AGENTS.md and docs/lessons.md. Coordinate vfs_continuity, vfs_prompt. Reuse $vfs-identity, $vfs-props, $vfs-match, $vfs-references, $vfs-repair. Keep existing v1 role envelopes. Only the coordinator writes.

Require keyframe-first Image-to-Video (I2V). No text-only video fallback. Use identity, props and match checks on every visible actor and location.

1. Approve front, three-quarter, profile and back character views with identical costume, height scale, anatomical marks, palette and neutral lighting. Keep environment plate, layout and light direction separate. Label image files by owner. Exclude unrelated reference objects and private metadata.
2. Pin model revision, seed, LoRA ID and weight, StyleRef and strength when supported. Record null for unavailable controls and retain the approved image references. A fixed seed alone cannot lock identity.
3. Establish First/Last Frame anchors of the same aspect and axis. Compare hand occupancy, scale, pose, horizon and shadows. Make the first frame from the supplied references. Pass its QA-accepted image as I2V input. Require the supplied approved last anchor for a controlled end. If the backend cannot honor it, stop and plan a cut or a shorter bridge. Do not interpolate across a cut.
4. Use Inpainting on a tracked local mask for an isolated mark. Use Outpainting for canvas extension with the subject protected. Recheck seams, unchanged regions and the next shot after each edit. Request a fresh keyframe for impossible geometry.
Return reference map, locked settings, start and end states, QA findings and next-shot linkage.
