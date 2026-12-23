---
name: vfs-motion-physics-control
description: Plan camera rigs, Motion Brush, motion transfer and physically credible animation. Alias motion_physics_control.
---
# motion_physics_control
Read AGENTS.md and docs/lessons.md. Coordinate vfs_director, vfs_prompt. Reuse $vfs-blocking, $vfs-effects, $vfs-match. Keep existing v1 role envelopes. Only the coordinator writes.

Choose one camera instruction with direction, travel, easing and duration. Pan and Tilt rotate about the camera; Zoom changes focal length; Dolly moves through space with parallax; Tracking follows subject velocity. For FPV define path, banking limits and clearance. Use a static plate for local VFX.

- Motion Brush: mark the moving region, feather boundary, give direction and speed, protect the face and background. Compare stationary landmarks and reject mask bleed.
- Video-to-Video or Mocap: use authorized movement, normalize skeleton and fps, retarget proportions, pin planted feet, check wrist and prop contacts, root drift and impossible joint bends. Fall back to key poses when the rig is incompatible.
- Validate Timing, Weight and Anticipation in a pose sheet. Mark load, contact, overshoot and settle. Example at 24 fps: load frames 12–23, release 24, land 42, settle through 54. Heavy objects need visible effort and deceleration. Confirm gravity, contact shadows and no sliding in slow replay. Stylized exceptions must be intentional.
Return the rig command, motion mask or transfer reference, protected areas, frame markers and repair owner.
