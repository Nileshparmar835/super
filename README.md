# The Yellow Coat

A fictional photo investigation for vertical video. Watch output/The-Yellow-Coat.mp4 or scan output/Contact.jpg. The original music, voice, effects, mixed track, timed captions and shot review are included. No downloaded stock footage or cloned speaker is used.

## Start a new film

Extract the complete folder, including .claude. Open the extracted folder in Claude Code and use a prompt such as the following.

> /direct-short Make a new fictional 55-second mystery about a hotel guest who appears in photographs taken fifty years apart. Keep the illustrated characters, dimensional camera moves and English Michael voice. Invent a new cast, sets, clues and final reversal. Work in a copy. Show the script and contact sheet, fix any visible problems, render the MP4 and check it. Use free local tools only.

Claude must adapt the code for the topic. Changing the script alone leaves the demo's visual timeline in place. No paid voice, media or rendering services are required. Access to Claude is separate. You can play or rebuild this example without Claude.

## Run it locally

Playback needs only an MP4 player. A rebuild uses a 64-bit computer, Python 3.12, a C++17 compiler named g++, FFmpeg with libx264 and ffprobe on PATH. The native renderer builds itself when first imported. Model weights and fonts are included. Initial package installation may require an internet connection. Use a writable folder.

**Windows** • Install Python 3.12, FFmpeg and a 64-bit MinGW-w64 g++ toolchain. Add their executable directories to PATH, reopen the terminal, then run Windows.bat --preview. Run Windows.bat for the finished film or Windows.bat --voice to regenerate the voice. Keep the MinGW bin directory on PATH for runtime libraries. The Windows launcher is supplied but untested. The production render was done on Linux.

**Linux** • From the extracted project directory, with g++ and FFmpeg installed, run

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python build.py --preview
    python build.py

Use python build.py --voice to rebuild speech and everything downstream. Default builds reuse the supplied Kokoro take. Set the environment variable WORKERS to 2 on memory-constrained computers. The default is 5. Rebuilds replace the files in output, so copy the project before editing. For just the existing film's verification run python check.py.

## Source map

| Area | Files and role |
|---|---|
| Research | docs/Reference-review.md, docs/Measurements.md, docs/Story.md |
| Narration | story.json, voice.py, diction.py, duration_graph.py, models/ and output/words.json |
| Moving sets | world.py generates textured polygon geometry. raster.cpp projects, clips, depth tests, shades and fogs it on the CPU. No GPU is required. |
| Characters | actors.py contains five hand-authored cartoon rigs and props. They are drawn in camera-facing screen space using projected floor anchors. |
| Camera and editing | film.py contains the cut list, scene blocking, evidence photos, title artwork and subtitle grouping. |
| Sound | sound.py synthesizes music, shutter effects, buzzes and cue accents. |
| Delivery | render.py composites frames and streams them to FFmpeg. check.py measures the encoded stream and writes SRT. The MP4 already includes subtitles. |

The sets are stylized composites of European streets. They do not reconstruct actual hotels or clinics. Landmarks are illustrated scenic elements. The renderer combines textured geometry, projected 2D actors and flat inserts, so it cannot duplicate the unknown original production system. Final review used frame samples, timing checks, automatic transcription and audio meters. No exact voice or perceptual match is claimed.

## Credits

Kokoro-82M from https://huggingface.co/hexgrad/Kokoro-82M with the INT8 ONNX and voice assets from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 . See models/LICENSE-Apache-2.0.txt. The local timing helper exposes the model's existing duration output in a temporary copy. Open Sans ExtraBold is bundled with its notice in assets. The speech utilities and basic vector pen build on the previous local demo. All episode staging, cast, locations and sound score are new.

The first acronym was re-recorded as one connected Kokoro token. pickup.json and pickup/ hold that line. diction.py fits it into the existing shot with FFmpeg and updates the word timings. The included movie was conformed after this correction. A complete rebuild renders directly with the corrected timing, so compression may differ slightly.
