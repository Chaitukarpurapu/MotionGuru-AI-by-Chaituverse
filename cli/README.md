# MotionGuru CLI Reference

Install locally:
```powershell
.\setup.ps1
```

Key commands:
```powershell
motionguru doctor
motionguru inspect-media input.mp4 --output analysis/
motionguru decode input.mp4 --output blueprint/
motionguru autoedit input.mp4 --language tinglish --style cinematic --captions active_word --sfx auto --aspect 9:16 --output output.mp4
motionguru edit-nl project.json "5 seconds daggara globe add cheyi."
motionguru quality-check output.mp4 --project project.json
motionguru api --port 8000
```
