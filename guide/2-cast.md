# 2. The cast

A hero is a block body with about ninety strands of hair, real cloth, and a face that is a sticker. The body can't act, so the hair, the face and the coat do.

## Make your own hero

```python
MILO = dict(
    coat="1f6b52", trim="e9f2dc", accent="ffd24a", pants="22303a", boots="4a2c1e", skin="f0cdb2",
    hair=("07130f", "12392b", "2c7d5f", "9fe0b8"),      # from the root to the tip, dark to bright
)
a = Courier("rook", "Milo", cap=False, bag=False, **MILO)
```

- `"rook"`: short hair, long coat, scarf. `"lark"`: bob, cap with a feather, short cape.
- `cap=`, `bag=`: with or without. `wear=` 0 to 1: how worn the clothes look.
- **One strong color for each hero.** Blue coat, red cape, green coat. Test: make the picture as small as a stamp. Do you still know who is who?
- Keep skin, hair and coat apart in brightness: light face, dark coat, hair in between, or the other way round.

## Faces

`a.face(frame, eyes, mouth)`. Frame 0 is the start, `int(1.2 * FPS)` is second 1.2. `None` leaves one of the two as it is.

- Eyes: calm open wide shut joy sad tear mad fierce left right down cry squeeze blink soft
- Mouths: line smile grin o talk1 talk2 talk3 sad wobble grit smirk shout small pout laugh none
- `lips(sh, a, "m3", "line")`: the mouth follows the recorded line and rests on `line` afterwards.
- `blink(a, sh, 0.8, 2.1)`: blinks at these seconds. Nobody should stare for longer than three seconds.
- Change the eyes a moment before the mouth. Surprise: wide eyes and a small mouth. Trying not to cry: `tear` and `smile`.

Your own stickers: draw a new eye in `studio/faces.py`, or paint over `studio/tex/rook_eyes.png` (4 x 4 faces on one sheet, same order as the list).

## Moving

```python
sh.play(a, lambda t, k: walk(t), (0, 0, 0), 180)        # pose over time, place, direction in degrees (0 looks to -Y)
```

- `walk(t)`, `run(t)`, `stand(t)`, `sitg(t)`: ready moves. Add joints on top: `stand(t, Head=(10, 0, 20), Chest=(6, 0, 0))`, each one is (nod, lean, turn) in degrees.
- `_at=` in a pose moves the hero: `dict(walk(t), _at=V((0, -1.2 * t, 0)))`. Speed that fits the steps: `stride()`.
- `handto(pose, "R", (x, y, z), q)`: puts a hand on a point of the body's own space. -Y is in front of him, his eyes are at a height of 1.3.
- `mixp(pose1, pose2, k)`: blend. `past(a, b, k)`: goes too far and comes back, good for surprise.
- Big moves need a small move the other way before them. Two or three pictures are enough.

## A hero that is not human

`films/starter/film.py` has `shade()`, the same body painted black with shining eyes. `Keeper` in `studio/beyond.py` is fourteen metres of letters with one red eye. Ask for what you need in one sentence: "a shopkeeper made of clocks, three metres high, only the eyes shine".
