# Contributing to MotionGuru AI by Chaituverse

Thank you for helping build an open, local-first AI video editing ecosystem.

## Contribution Standards
Every new motion preset, caption style, transition, 3D scene, SFX synth, or agent skill must include:
1. **Preview:** Deterministic screenshot, SVG/Canvas preview, or sample render command.
2. **Author & License:** Original MIT code or verified compatible OSS attribution in `NOTICE.md` and `docs/license-audit.md`.
3. **Dependencies & Hardware:** Explicit CPU-first fallback when WebGL/GPU/ML extras are unavailable.
4. **Tests:** Unit and integration tests under `tests/` (`pytest`) and/or Playwright checks under `apps/web/tests/`.

## Development Setup (Windows PowerShell)
```powershell
git clone https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse.git
cd MotionGuru-AI-by-Chaituverse
.\setup.ps1
```

## Pull Request Checklist
- Keep existing CLI commands and JSON project schemas backward compatible (`schema_version` bumped only on breaking changes).
- Never commit private media, `.env` secrets, Google Drive tokens, or third-party commercial asset packs.
- Run `python -m pytest -q` and `npm --prefix apps/web run lint` before submitting.
