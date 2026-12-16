# AGENTS.md — Cross-Agent Capabilities (Codex, Antigravity, Claude Code, CLI)

All AI coding assistants share one deterministic editing engine via CLI (`motionguru <command>`) and local MCP tools (`motionguru-mcp`).

## Shared Command Contract
Every slash command listed in `skills/commands.json` maps 1:1 to a CLI subcommand and JSON API endpoint:
- `/analyze` -> `motionguru analyze <video> --output analysis/`
- `/autoedit` -> `motionguru autoedit <video> --language tinglish --style cinematic --captions active-word --sfx auto --motion balanced --aspect 9:16 --output out.mp4`
- `/decode` -> `motionguru decode <video> --output VIDEO.md`
- `/director` -> `motionguru director <project.json> --intensity professional`
- `/captions` -> `motionguru captions style <srt> --style <1..30> --output out.ass`
- `/sfx` -> `motionguru sfx <category_28> --output sfx.wav`
- `/quality-check` -> `motionguru quality-check <video> --project project.json`
- `/nl-edit` -> `motionguru edit-nl <project.json> "<instruction>"`

See `skills/COMMANDS.md` and `.claude/skills/motionguru/SKILL.md` for full parameter schemas, error handling, and examples.
