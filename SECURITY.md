# Security & Privacy Architecture (`SECURITY.md`)

## Supported Threat Model & Controls
1. **Local-First Processing:** Video, audio, transcripts, and personal brand profiles stay on the user's machine by default. Remote LLM/multimodal providers and Google Drive sync are strictly opt-in via explicit credentials in `.env.local` or user settings.
2. **Path Traversal Protection:** All file reads, uploads, project loads, and output exports normalize and validate paths against authorized project/media roots (`engine/security.py`), rejecting `..` escapes, null bytes, and overwriting original source files.
3. **Argument-Array Subprocesses:** FFmpeg, FFprobe, and optional CLI integrations always execute with `shell=False` and explicit argument arrays. Transcript text, filenames, and user-provided JSON strings are treated strictly as untrusted data (ASS override sequences `{`, `}`, `\` are sanitized before subtitle generation).
4. **Upload Validation:** Extension allowlisting (`.mp4`, `.mov`, `.webm`, `.mkv`, `.mp3`, `.wav`, `.m4a`, `.png`, `.jpg`, `.webp`, `.srt`, `.vtt`, `.json`, `.glb`, `.gltf`), configurable byte limits, and atomic temporary-file handling with automatic cleanup.
5. **No Secrets in Source Control:** `.gitignore` blocks `.env`, `.env.local`, `data/`, OAuth credentials, `sfx_pack/`, `raw/`, and temporary render artifacts.

## Reporting a Vulnerability
Open a private security advisory on https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse/security or email the maintainer via the repository profile.
