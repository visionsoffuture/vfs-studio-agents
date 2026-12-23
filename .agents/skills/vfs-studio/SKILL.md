---
name: vfs-studio
description: Run VFS creative development, preflight, voice, postproduction and review. სრული სტუდიის კოორდინაცია.
---
Read AGENTS.md. Create brief.json with id, duration in seconds, fps, language, audience and locks. Start a fresh revision. For each requested stage spawn the vfs_ role, wait for its JSON, pass it downstream and save it. If delegation is unavailable disclose single-session fallback and use corresponding skills.
1. Creative: observer → director → writer → growth → critic → analyst. Keep five openings and a shared body. Use awaiting_data without analytics. Run python studio.py check FOLDER.
2. Production: continuity → prompt → voice → sync. Create plan.json using examples/plan.json. Run python production.py lint PLAN. Inventory references and measure takes before any paid generation. Missing takes or footage block rendering, not planning.
3. Post: editor → sound → captions. Coordinator executes reviewed render and srt commands in README, then scan. Pass actual results to qc. Run python studio.py team FOLDER and require human approval separately.
On revise send evidence to the earliest affected owner, create a new revision and recheck dependencies. Stop after two failed revisions for a decision. Never publish automatically. Send measured results to analyst after release.
