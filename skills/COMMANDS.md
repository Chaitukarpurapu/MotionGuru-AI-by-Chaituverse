# MotionGuru AI Slash Commands & CLI Adapter Reference (`53 Commands`)

All AI assistants (Claude Code, Codex, Antigravity) share one deterministic editing engine via the `motionguru` CLI and `motionguru-mcp` stdio server.

## Command Contract Template
- **Inputs:** Always pass validated local paths (`safe_resolve_path`) or schema `2.0` project JSON.
- **Error Handling:** Non-zero exit code + structured stderr (`MotionGuru error: ...`); pending cuts block export (`render`) until explicitly reviewed; source files are never overwritten.
- **Output Formats:** JSON, `VIDEO.md` + 8 companion JSONs, SRT/VTT/ASS, 48kHz WAV, PNG previews, and FFprobe-validated MP4/WebM/GIF.

## Full Command Index

| Command | CLI Equivalent | Purpose | Example |
|---|---|---|---|
| `/guru` | `motionguru doctor` | Verify tools, CPU/GPU profile & assist | `motionguru doctor` |
| `/analyze` | `motionguru inspect-media` | Full metadata, visual, audio & semantic JSONs | `motionguru inspect-media in.mp4 --output analysis/` |
| `/autoedit` | `motionguru autoedit` | End-to-end analyze, direct, render & QC | `motionguru autoedit in.mp4 --language tinglish --style cinematic --captions active_word --sfx auto --motion balanced --aspect 9:16 --output out.mp4` |
| `/director` | `motionguru director` | 10-question sentence planner | `motionguru director in.mp4 --intensity professional --output proj.json` |
| `/storyboard` | `motionguru director` | Shot-by-shot visual plan | `motionguru director in.mp4 --intensity clean --output board.json` |
| `/decode` | `motionguru decode` | Reverse-engineer video to `VIDEO.md` + 8 JSONs | `motionguru decode ref.mp4 --output decoded/` |
| `/reference` | `motionguru decode` | Extract `VIDEO DNA` fingerprint | `motionguru decode ref.mp4 --output ref_dna/` |
| `/script` | `POST /api/prompts/compile` | Compile goal into 14-section brief | `curl -X POST http://127.0.0.1:8000/api/prompts/compile ...` |
| `/hook` | `motionguru edit-nl` | Boost opening 0–3s hook energy | `motionguru edit-nl proj.json "First three seconds energetic ga undali"` |
| `/retakes` | `motionguru inspect-media` | Flag stutters & repeated starts | `motionguru inspect-media in.mp4 --output analysis/` |
| `/remove-silence` | `motionguru analyze` | Propose silence cuts (pending review) | `motionguru analyze in.mp4 --output cuts.json` |
| `/cleanup` | `motionguru review` | Interactive cut/keep approval | `motionguru review cuts.json` |
| `/captions` | `motionguru captions` | Transcribe, style (30 styles), burn | `motionguru captions style words.srt --style active_word --output cap.ass` |
| `/caption-lab` | `POST /api/captions/export` | Live text preview + readability score | `motionguru captions style words.srt --style editorial --output cap.ass` |
| `/tinglish` | `motionguru autoedit --language tinglish` | Tinglish speech & brand dictionary | `motionguru autoedit in.mp4 --language tinglish --output out.mp4` |
| `/telugu` | `motionguru captions style --style native_telugu` | Native Telugu typography | `motionguru captions style te.srt --style native_telugu --output te.ass` |
| `/translate` | `motionguru captions transcribe` | Multilingual Whisper transcription | `motionguru captions transcribe in.mp4 --language te --output out.srt` |
| `/motion` | `motionguru motion` | Render JSON motion scenes | `motionguru motion examples/intro.json --output intro.mp4` |
| `/kinetic` | `motionguru captions style --style word_kinetic` | Kinetic word-by-word captions | `motionguru captions style words.srt --style word_kinetic --output k.ass` |
| `/3d` | `motionguru edit-nl` | Insert 3D Globe / Tech Icon layer | `motionguru edit-nl proj.json "5 seconds daggara globe add cheyi"` |
| `/camera` | `motionguru edit-nl` | Apply 30 camera movement presets | `motionguru edit-nl proj.json "Add a smooth camera push-in"` |
| `/transition` | `motionguru director` | Context-matched transitions | `motionguru director in.mp4 --intensity dynamic --output proj.json` |
| `/behind-me` | `motionguru edit-nl` | Behind-presenter depth + safe fallback | `motionguru edit-nl proj.json "Na face venakala ChatGPT logo pettu"` |
| `/background` | `motionguru render` | Clean cut & backdrop composition | `motionguru render in.mp4 --decisions cuts.json --output out.mp4` |
| `/remove-background` | `engine.segmentation` | Segmentation mask & confidence check | `python -c "from engine.segmentation import segment_presenter_frame"` |
| `/emoji` | `GET /api/assets/metaphor` | Contextual emoji resolution | `curl "http://127.0.0.1:8000/api/assets/metaphor?q=growth"` |
| `/sticker` | `GET /api/assets/metaphor` | Contextual sticker & Claude disambiguation | `curl "http://127.0.0.1:8000/api/assets/metaphor?q=claude+ai"` |
| `/gif` | `motionguru autoedit --output out.gif` | Export compressed GIF preview | `motionguru autoedit in.mp4 --output preview.gif` |
| `/broll` | `motionguru director` | Plan negative-space visual cards | `motionguru director in.mp4 --output proj.json` |
| `/sfx` | `motionguru sfx` | Synthesize 28 WAV SFX categories | `motionguru sfx digital_interface --output ui.wav` |
| `/music` | `motionguru mix --music` | Duck music under speech (-14 LUFS) | `motionguru mix in.mp4 --music bed.mp3 --music-volume 0.16 --output out.mp4` |
| `/sound-design` | `motionguru mix` | Multi-cue SFX & loudness mix | `motionguru mix in.mp4 --sfx hit.wav --output out.mp4` |
| `/voice-clean` | `motionguru edit-nl` | Lock original voice clarity | `motionguru edit-nl proj.json "Keep my original voice"` |
| `/color-grade` | `motionguru edit-nl` | Apply color treatment | `motionguru edit-nl proj.json "Make this scene cinematic"` |
| `/cinematic` | `motionguru autoedit --style cinematic` | Cinematic pacing & subtitles | `motionguru autoedit in.mp4 --style cinematic --output out.mp4` |
| `/documentary` | `motionguru autoedit --captions documentary` | Vintage Dossier documentary look | `motionguru autoedit in.mp4 --captions documentary --output out.mp4` |
| `/finance` | `motionguru autoedit --captions finance` | Swingdom financial charts & counters | `motionguru autoedit in.mp4 --captions finance --output out.mp4` |
| `/fashion` | `motionguru autoedit --captions luxury_fashion` | TriASHVA luxury gold styling | `motionguru autoedit in.mp4 --captions luxury_fashion --output out.mp4` |
| `/podcast` | `motionguru autoedit --captions bold_podcast` | Bold podcast captions | `motionguru autoedit in.mp4 --captions bold_podcast --output out.mp4` |
| `/educational` | `motionguru autoedit --captions editorial` | Educational clarity & diagrams | `motionguru autoedit in.mp4 --captions editorial --output out.mp4` |
| `/devotional` | `motionguru autoedit --captions native_telugu` | Devotional Telugu storytelling | `motionguru autoedit in.mp4 --language te --captions native_telugu --output out.mp4` |
| `/brand` | `GET /api/brands` | Load/edit Personal Brand Memory | `curl http://127.0.0.1:8000/api/brands` |
| `/thumbnail` | `motionguru motion --preview` | Render high-res thumbnail PNG | `motionguru motion examples/intro.json --output unused.mp4 --preview thumb.png` |
| `/seo` | `POST /api/prompts/compile` | Transcript-grounded hook & title pack | `curl -X POST http://127.0.0.1:8000/api/prompts/compile ...` |
| `/publish-pack` | `motionguru decode` | Export MP4 + VIDEO.md + JSON bundle | `motionguru decode final.mp4 --output publish/` |
| `/quality-check` | `motionguru quality-check` | Black/freeze/clipping/safe-zone QC | `motionguru quality-check out.mp4 --project out.project.json` |
| `/low-spec` | `motionguru autoedit --low-spec` | CPU-only Windows low-resource mode | `motionguru autoedit in.mp4 --low-spec --output out.mp4` |
| `/preview` | `motionguru motion --preview` | Single-frame PNG render preview | `motionguru motion scene.json --output unused.mp4 --preview check.png` |
| `/render` | `motionguru autoedit` | Render full project timeline | `motionguru autoedit in.mp4 --output final.mp4` |
| `/export` | `motionguru autoedit --aspect` | Export Reels/Shorts/YouTube/WhatsApp | `motionguru autoedit in.mp4 --aspect 9:16 --output reel.mp4` |
| `/fix` | `motionguru quality-check` | Inspect & resolve QC warnings | `motionguru quality-check out.mp4 --project proj.json` |
| `/undo` | `POST /api/timeline/undo` | Revert last timeline edit | `curl -X POST http://127.0.0.1:8000/api/timeline/undo ...` |
| `/redo` | `POST /api/timeline/redo` | Reapply reverted timeline edit | `curl -X POST http://127.0.0.1:8000/api/timeline/redo ...` |
