# 7. Color, captions, sound

`python cut.py FILM` does all three. Look at the colors first: `python cut.py FILM --sheet`.

## Color

Every shot has a look in `story.py`: night, day, rain, sunset, snow, red, gate, slam, grey, gold, dawn. The looks are in `tools/grade.py`: exposure, contrast, saturation, a color in the shadows, one in the lights, glow, a dark edge and film grain. The last two numbers, `middle` and `top`, are what makes daylight look like a film: the middle tones go down, white stays white, and the sky gets darker towards the top. If the light is behind a hero, the face is in shade already: `"sunset~.4"` uses only 0.4 of it. A shot can change its look: `("blend", "grey", "gold", 1.35, 0.9)` starts at second 1.35 and takes 0.9 seconds.

## Captions

One word at a time, in capitals, in the lower middle. Every hero has their own color, so nobody has to ask who is talking. Color and glow are in `CAST`, size and place at the top of `cut.py`.

Keep the lower fifth and the right edge of the picture free: the apps put their buttons there.

A word must never cover the thing the line is about. Look at every shot where somebody shows something. In `story.py`, `CAPTION_HEIGHT = {"f13": 0.742}` puts the words of line f13 lower (0 is the top of the picture, 1 the bottom), and `NO_CAPTION = {"f25"}` leaves the words of f25 away because they are written in the picture already.

## The blows

`HITS = {"s06": (0.12, 3)}`: at second 0.12 of shot s06 the picture is pure black and white for three pictures, then the lens jumps. A third number adds a white flash. Use it on the three or four biggest moments. On every cut it is only noise.

## Sound

`sound.py` is a list: shot, second, sound, loudness, left or right. All sounds are made by `tools/sounds.py` from noise and sine waves, so nobody can claim them. `python tools/sounds.py all` writes them into files to listen to.

- Cloth, steps and wind under everything, very quiet. Without them a film sounds like a slideshow.
- The air before a blow (`riser`) ends exactly on it. Then the blow. Then nothing for half a second.
- While somebody speaks, music and effects step back on their own.
- Your own music: `films/FILM/sound/music.ogg`. Only use music you made or have a licence for.
- The result is as loud as YouTube and Instagram play it, -14 LUFS.

## The finished film

`out/FILM/FILM.mp4`. Watch it once on a phone with sound, and once without. If you understand the story without sound, the captions and the faces work.
