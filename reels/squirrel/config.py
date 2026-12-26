"""Every render setting lives here."""
W, H, FPS = 1280, 720, 24
SAMPLES = 24
SEED = 7                     # fixed, so a frame always looks the same
SHUTTER = 0.5                # motion blur, in frames
GRAIN, VIGNETTE = 0.022, 0.32
FADE_IN, FADE_OUT = 0.4, 1.6 # seconds
# shot: (start second, length)
SHOTS = {1: (0.0, 5.0), 2: (5.0, 4.0), 3: (9.0, 4.5), 4: (13.5, 5.5), 5: (19.0, 4.0), 6: (23.0, 7.0)}
# 1 Blender unit = 10 cm. Sun comes from the front left, low.
SUN_AZ, SUN_EL = -42.0, 27.0
FOG = 1 / 260.0
STEPS_PER_SEC = 4
