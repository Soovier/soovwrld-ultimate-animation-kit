# When something looks wrong

Say three things: **the second, what you see, what you want.**

> At one minute six, the dust hides his face. Keep it thin, and low on the ground.

| What you see | Why | What helps |
|---|---|---|
| dust or smoke hides the hero | too dense, rises too high | `dens` down to 0.35, `up` and `lift` close to 0, start it beside the feet |
| black squares in the smoke | light needs more steps to get through | `bpy.context.scene.cycles.transparent_max_bounces = 96` |
| the face is dark | light comes only from behind | a small `keyl` beside the camera, power 10 to 40 |
| no shadows on the floor | another lamp fills them up | switch lamps off one by one, lower `fill` |
| it looks like a toy | everything is sharp, camera too high | `fstop` 2, camera at the height of his eyes or lower, something blurred in front |
| the hero looks like a statue | no small moves | `stand(t)` breathes, add `blink`, wind and a turn of the head |
| a hand goes through the body | angles were guessed | `handto` with a point, then look at it from the side |
| feet slide | speed does not fit the steps | `_at` moves with `stride(hz)` metres a second |
| nobody knows where to look | two bright things | darken one, or blur it |
| the cut feels slow | silence before the first word of a shot | start the line at 0.05 and cut the shot shorter |
| captions hide the face | face is too low in the picture | aim the camera lower, so the head moves up |
| a word covers what the line is about | all words sit at the same height | `CAPTION_HEIGHT` or `NO_CAPTION` in `story.py` |
| daylight looks flat, like a game | the ground is as bright as the face | `middle` of that look in `tools/grade.py` up to 1.6 or 1.8 |
| a voice says a wrong word | the model guessed | another seed, or write the word the way it sounds |

Change one thing, render one picture with `--test --frame 0.7`, look, then the next thing. Three changes at once and you will not know which one helped.
