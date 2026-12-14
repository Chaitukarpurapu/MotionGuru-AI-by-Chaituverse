# MotionGuru AI by Chaituverse

## What’s that move called?

Search **chuttu** for Orbit, **venakala** for Text behind subject or **daggariki** for Dolly in. Compare C03 and C04 at half speed. Watch the white posts at the edges as the orange head gets larger.

[Download the offline gallery](index.html) · [Watch the 32-second Tinglish sampler](MotionGuru-Moves.mp4)

Save the raw HTML file and open it in a browser. All 24 demonstrations are drawn locally. Switch the descriptions between English and Tinglish. Add moves in shot order, set the subject and seconds per shot, then copy the English prompt or save VIDEO.md. Each pick creates one sequential shot. The selection resets on reload.

| Collection | IDs | Practice |
| --- | --- | --- |
| Camera | C01–C08 | Compare position, angle and lens changes in the same virtual scene. |
| Graphics | M01–M08 | Try a path draw for a chart or stagger five markers. |
| Typography | T01–T08 | Compare a clipped title with a spoken word highlight. |

## Use from a project

The project instructions in [AGENTS.md](AGENTS.md) describe three workflows for identifying effects, directing shots and teaching new terms. The CLI uses Node.js 18+ with no dependencies.

```sh
node direct.mjs find chuttu
node direct.mjs brief "Chai at sunrise" C06 M04 T01
```

## Contribute a move or language

Choose a stable ID in the relevant collection. Add a row to [the catalog](moves/catalog.json) with its name, English and Roman Telugu descriptions, precise prompt and search terms. Implement the drawing in [draw.js](moves/draw.js) using normalized time from 0 to 1. For a third language, append a translation to each row, update the schema check in build.mjs and map the language selector to its column in moves/page.html. Update counts and test expectations when adding entries. Run `node build.mjs` and `node test.mjs`. The tests simulate DOM actions. Check layout and downloads in a browser as well.

The optional video renderer uses @napi-rs/canvas, DejaVu Sans and FFmpeg. Run the following in Bash after installing the renderer dependency.

```sh
node reel.cjs | ffmpeg -f rawvideo -pix_fmt rgba -s 720x1280 -r 24 -i - -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags faststart preview.mp4
```

## Inspiration

Shohei Ohtaki’s [motion-prompt](https://github.com/showheyohtaki/motion-prompt) inspired the idea of naming techniques visually across languages. MotionGuru uses its own examples, IDs, prompts, artwork and rendering code.
