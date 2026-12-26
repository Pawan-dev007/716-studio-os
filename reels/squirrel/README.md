# The acorn: a 30 second film made from code

First person squirrel, autumn forest, six shots, matched shot by shot to the reference clip (see `DIRECTION.md`). Everything is built by Python inside Blender 5.2 (`bpy`).
No AI video, no downloaded models, no photos, no sound files.

How the files connect:

1. `config.py` holds every setting: size, frame rate, shot times, sun, haze, grain, random seed.
2. `geo.py` makes shapes from numbers (leaves, ferns, moss, trees), `mats.py` colors them, `world.py` plants the forest.
3. `hero.py` builds the paws, fur, tail and acorn. `shots.py` moves them and the camera, second by second.
4. `render.py` draws frames (`render_frame`), `full.sh` draws all 720. Stop and start it any time, it carries on.
5. `sound.py` writes the WAV with numpy. `finish.py` adds grain, dark corners, the eye blinks and fades, and joins it all into an MP4.

`t.sh DIR "shot frame"` draws quick half size test frames. If rendering is too slow, lower the size and sample numbers in `full.sh`.

    ./full.sh frames
    python sound.py sound.wav
    python finish.py frames film.mp4 sound.wav      # without ffmpeg: python finish.py frames finished_png
