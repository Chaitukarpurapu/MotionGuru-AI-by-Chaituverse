# Integrations Directory

MotionGuru AI by Chaituverse separates optional external or license-sensitive integrations cleanly from the MIT core:
- **Claude Code:** `.claude/skills/motionguru/SKILL.md` + `CLAUDE.md`
- **Codex / Agent Runners:** `AGENTS.md` + `skills/commands.json`
- **MCP Tool Server:** `motionguru-mcp` (`src/motionguru/mcp_server.py`)
- **HyperFrames (Apache 2.0):** Optional HTML/CSS-to-MP4 bridge (`npx hyperframes`)
- **Remotion (Team License <=3 free):** Optional React Three Fiber template export target (never required for core MotionGuru rendering)
- **Google Drive Sound Vault:** Opt-in via `.env.local` OAuth client credentials (`GOOGLE_DRIVE_CLIENT_ID`, `GOOGLE_DRIVE_CLIENT_SECRET`, `GOOGLE_DRIVE_FOLDER_ID`) with automatic local folder fallback.
