# Snow Day (3D short, vertical, 17.5 s)
Walt shovels, gets proud, and the snow comes back down on his head. Then the green 716 truck clears the driveway while he watches. Coffee. "Put the shovel down." Sign with the phone number.

Everything is modelled, animated, lit and rendered in Blender 5.2 (Cycles) from Python. No stock models, no AI video, no samples in the music.

- `kit3d.py` modelling tools. `cast.py` Walt and the shovel. `truck.py` the plow truck. `world.py` the street and the snow the plow pushes. `film.py` the six shots. `sound.py` score and effects.
- `./render.sh` renders the frames (it can be stopped and resumed), `./finish.sh` builds `film.mp4`.
- One frame to look at: `python film.py s2 --frames 20 --pct 67 --spp 8 --out /tmp/x`. A `.blend` you can open: add `--blend`.

## A new story with the same cast
Add a function to `film.py` like `s1`, give it a length in `SHOTS` and a caption in `CAPS`. Pose with `Walt.pose()`, `Shovel.aim()` and `Truck.pose()`.
