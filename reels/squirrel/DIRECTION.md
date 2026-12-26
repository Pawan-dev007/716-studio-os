# The acorn

Made by following the seven prompt cards in order. The reference clip is the target for every picture.
Hero: a squirrel seen in first person, running through an autumn forest to hide an acorn in a tree hole.
100% code: no AI video, no downloaded 3D models, no photos, no sound files. Drawn in Blender by Python.
30 seconds, 24 frames per second, 1280 by 720, 720 frames.

## Prompt 1: the shot list

| Shot | Start | Length | What happens | Camera move | Mood |
|---|---|---|---|---|---|
| 1 | 0.0 | 9.0 | Runs along a mossy branch high in the trees, blinks, glances down, leaps to the next branch | Fast and low, bobs with each bound, whip left, long leap | Free, awake |
| 2 | 9.0 | 3.0 | Head first down a pale trunk to the leaves | Straight down, twisting a little | Rushing |
| 3 | 12.0 | 5.0 | Finds the acorn between moss and oak leaves, blinks, reaches out | Slow creep in, small sniffing nods | Curious |
| 4 | 17.0 | 4.0 | Holds the acorn up to its eyes and turns it, focus moves to the forest | Almost still, focus pull | Wonder |
| 5 | 21.0 | 2.5 | A hawk crosses the sun, a red leaf falls | Whip up to the sky | Danger |
| 6 | 23.5 | 6.5 | In the tree hole: acorn onto the pile, tail curls in, looks out at the forest | Looks down, whips to the hole, eases back, slow fade | Safe, home |

Six colors: leaf orange #c8641e, leaf brown #7a4a24, bark #5a4632, bark light #7a6045, moss #7f9422, haze #aebcc4.

## The other prompts

2. Engine: `render_frame(shot, t)`, one config file, fixed random seed, test frames at 640 by 360 in under 60 seconds.
   The card says numpy and Pillow only. This film uses Blender, because that is the look that was asked for.
3. World: ground from noise, 4000 or more leaves in oranges and browns, ferns from curves, 30 or more trees with branches that split, bark #5a4632 and #7a6045, warm sun from the left, haze, light rays.
4. Hero: two front paws and a bushy tail, fur #b5651d, belly #e8c9a0, running at 4 steps per second with a head bob, a pose holding the acorn up. Check: 12 frames of the run on one sheet.
5. Camera: smooth keyframes, motion blur, shallow focus, grain, dark corners, shake that grows with speed, quick fade in, slow fade out. Check: shots 1 and 4, with the time per frame.
6. Sound: wind, rustle, steps on the frames where paws land, birds, low pad quieter than the effects, 44,100 Hz stereo.
