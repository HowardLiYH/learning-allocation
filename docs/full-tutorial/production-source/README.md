# Recorded production source

This is the revised renderer and script used for the Learning Allocation tutorial. It is a production snapshot, not a new research implementation. `source/learning.py` holds the narration and LaTeX; `output/learning-timing.json` holds measured sentence timings.

The original workflow uses separate Manim and Kokoro Python environments, TeX Live, dvisvgm, FFmpeg and Avenir Next. Environment inventories are included. Paths in `build_video.py` and `audio_build.py` follow the original workspace layout and need configuring on another machine. Model/voice weights and fonts are not redistributed.

Voice: Kokoro `am_michael`, speed 1.0; model revision `f3ff3571791e39611d31c381e3a41a3af07b4987`. Voice SHA-256: `9a443b79a4b22489a5b0ab7c651a0bcd1a30bef675c28333f06971abbd47bd37`. Sentence boundaries are measured; balanced phrase subdivisions inside long sentences use proportional text estimates; cues are at least 1.2 seconds.

After providing those dependencies and paths, generate narration with `audio_build.py learning` and render with `build_video.py learning`. Shared helper files also contain the other project’s mode; only this project’s script and timing manifest are included. Package and equation-export helpers should be scoped to this project when reproducing from this single-project snapshot. For native GitHub playback, `review-tools/build_web_video.py learning` compresses the complete MP4 while retaining 1080p, chapters and captions. No training or market acquisition is required.
