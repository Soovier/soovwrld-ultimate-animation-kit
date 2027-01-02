# 5. The camera

**Pretend a real person is holding it.** They run behind the hero, they step closer when somebody whispers, and they look the wrong way for a moment when something goes wrong.

```python
sh.shot(path, lens, shake, dof=point_in_focus, fstop=2.5)
path = lambda t, k: (where_it_is, what_it_looks_at, roll_in_degrees)      # roll is optional
```

`t` is seconds, `k` runs from 0 to 1. Distances are metres, a hero is about 1.9 high.

## Moves to copy

| Feeling | Move | Look at |
|---|---|---|
| follow me | behind the hero at hip height, 2.5 to 3 m away, 27 mm | starter s01 |
| come closer | `lerp(2.4, 2.0, ss(k))`, slow push towards the face, 45 to 60 mm | starter s03 |
| wait, what? | whip: 0.3 seconds from one thing to the other, then it stands still and trembles | starter s05 |
| far too close | jump forward in the first 0.3 seconds, 40 mm | starter s06 |
| small against big | camera on the floor, 20 to 24 mm, giant behind the hero | return_to_sender s30 |
| no way out | everything goes past the camera, hero runs towards us | return_to_sender s19 |
| his eyes | the hero's own view, both hands in the picture | return_to_sender s27 |
| nobody is coming | camera does not move at all, hero is small in the middle | return_to_sender s25 |

- `ss(x, a, b)` starts and ends softly. `out(x, a, b)` starts fast and lands softly, good for whips. `lerp(a, b, k)` goes from a to b.
- `shake`: 0.003 a calm hand, 0.006 walking, 0.012 running. More looks like an earthquake.
- `+ 0.04 * jolt(t - 0.62)` adds a hit at second 0.62.
- `fstop` 1.8 to 2.5 blurs the background behind a face, 4 to 5.6 keeps a place sharp. Blur is what turns plastic blocks into a movie.
- Lenses: 20 to 27 mm for places and running, 35 mm for two people, 45 to 60 mm for feelings.

## Cutting

- Half of the shots in the fast reference video are shorter than one and a half seconds. The calm one takes 2.2 seconds.
- Cut **while** something moves, not after it stopped.
- Let the eye stay where it is: if the key is on the left at the end of a shot, start the next one on the left.
- Hide a cut in a movement: a letter flies over the picture, a door closes, the camera whips.
- Write the three or four blows of the film first. Everything before a blow gets faster, everything after it stands still.
