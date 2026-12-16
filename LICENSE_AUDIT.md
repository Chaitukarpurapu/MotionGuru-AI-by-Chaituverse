# License Audit Summary (`LICENSE_AUDIT.md`)

For the complete dependency, asset, and model license matrix see [docs/license-audit.md](docs/license-audit.md).

## Key Architectural Safeguards
- **Core Codebase:** MIT (`LICENSE`).
- **Remotion:** Never required at runtime; optional integration clearly discloses Remotion's <=3 headcount threshold.
- **GSAP:** Never used as the internal visual timeline builder engine (respecting GreenSock's Webflow non-compete); MotionGuru's timeline editor uses an original MIT deterministic interpolation core.
- **edge-tts (GPL-3.0):** Not vendored into the MIT codebase; treated strictly as an optional user-installed subprocess adapter.
- **User Private Sound Packs & API Keys:** Ignored via `.gitignore`, never shipped in git history.
- **Third-Party Brand Marks:** Authorized user uploads or clean text/geometric badges only — no unverified or unauthorized trademark redistribution.
