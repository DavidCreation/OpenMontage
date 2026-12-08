# Render kit: Banff Town at Christmas

Everything except the photos is here: 12 narration files (one per scene), original music, narrator image, photo list and the render script. Runtime about 9 min 23 s, 1920x1080.

## Needs
- Python 3.10+ with: `pip install numpy soundfile pillow`
- ffmpeg on PATH

## Steps (run from this folder)
1. `python scripts/download_photos.py`  (downloads 65 Unsplash photos into assets/images/raw)
2. `python scripts/build.py`  (renders renders/final.mp4; takes a while)

The narrator and the "That Canadian Guy" label fade in only while he is talking.
Photo credits for the description are in CREDITS.md.
