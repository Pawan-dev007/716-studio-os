"""Every render setting lives here."""
W, H, FPS = 1280, 720, 24
SAMPLES = 24
SEED = 7                     # fixed, so a frame always looks the same
SHUTTER = 0.5                # motion blur, in frames
GRAIN, VIGNETTE = 0.022, 0.32
FADE_IN, FADE_OUT = 0.4, 1.6 # seconds
# shot: (start second, length)
SHOTS = {1: (0.0, 9.0), 2: (9.0, 3.0), 3: (12.0, 5.0), 4: (17.0, 4.0), 5: (21.0, 2.5), 6: (23.5, 6.5)}
BLINKS = (3.9, 8.75, 13.3)    # the squirrel's eyelids close for a moment
# 1 Blender unit = 10 cm. Sun comes from the front left, low.
SUN_AZ, SUN_EL = -36.0, 36.0
FOG = 1 / 210.0
STEPS_PER_SEC = 4

# brightness of each shot, matched to the reference frames
EXPOSURE = {1: .30, 2: .22, 3: .0, 4: -.02, 5: .22, 6: .34}
