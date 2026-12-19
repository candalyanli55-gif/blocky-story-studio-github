# Blocky Story Studio

Make narrated, captioned **Roblox-style animated story shorts** (TikTok 9:16, 1080×1920, 30 fps) entirely in code.
No AI image or video generator: blocky characters, a bright 3D town, camera moves, word-synced captions and sound
effects are rendered with **Three.js + Remotion** from plain data files.

Designed to be driven by an AI assistant (Claude): you describe the story, record the voice-over (e.g. with
ElevenLabs), and the assistant writes the shot list as data and renders the video.

## Features
- Blocky avatars with drawn faces that talk, blink and change expression on cue
- Beards, moustaches, headscarves, caps, traditional and festive clothes
- Sets: bright town street with shops, tea house, wedding street, kitchen, night room, volcano, courtyards
- Crowds that walk, cheer and wear their own colour palettes
- Gestures: wave, point, line dance (govend), sit, sip tea, sweep, and more
- One-word captions in sync with the voice (speech alignment with faster-whisper), big keyword headlines
- Sound-effect mixer (voice + short effects, optional music)
- Fast rendering without a GPU

## Quick start
```
npm install
pip install faster-whisper numpy opencv-python-headless imageio-ffmpeg
python projects/kurden/make_story.py        # example generator (needs projects/kurden/words.json)
npx tsx scripts/build-video.ts projects/kurden
npx remotion render src/index.ts Final out/video.mp4 --props=projects/kurden/final.json --gl=angle
```
Your own voice-over: put it in `projects/<name>/audio/narration.wav` and align it with
`ALIGN_LANG=de python scripts/align.py ...` (see `scripts/`).

Note: the example project uses a few short pops and whooshes (`pop_b`, `whoosh_air`, `riser`, ...) from a private
sound pack that is not included. Put your own CC0 sounds with those names into `sfx/`, or change the names in the
generator.

## Licence
Code: MIT (see `LICENSE`). Sound effects in `sfx/`: CC0, sources in `sfx/credits.json`. Font: Poppins, SIL OFL.
