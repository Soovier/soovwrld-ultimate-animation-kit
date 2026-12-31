# One-Tap Aura

Blocky heroes, a movie sky, and one tiny move that breaks the world. A hero who can't be bothered, an army that can, and a loop that starts again before you notice. Made for "In this server, you never..." shorts.

![Six frames from the film and the five steps of its format](images/one-tap-aura.jpg)

**This one comes with everything:** the 61-second film *Never Wake The Scripter* as 33 shots you can open and change, four characters, a town, three skies, a sword the size of a tower, a planet, a starter file to copy and a Google Colab notebook. It is all in [`kit/one_tap_aura/`](../kit/one_tap_aura). It doesn't use `set.blend` or `film.py`, and nothing is downloaded or modeled by hand: every shape is Python.

**Inspired by** the short films of [@idlemerchantrng on TikTok](https://www.tiktok.com/@idlemerchantrng). Everything here was built from scratch: no footage, models, characters or text of theirs. Not affiliated with or endorsed by them. Make your own hero, rule and story with it, not a copy of somebody else's video.

- [The format](#the-format)
- [Make your first shot](#make-your-first-shot)
- [Render on Google Colab](#render-on-google-colab)
- [Prompts to copy](#prompts-to-copy)
- [The fix formula](#the-fix-formula)
- [The look](#the-look)
- [Hero, faces and acting](#hero-faces-and-acting)
- [Mistakes this kit already made for you](#mistakes-this-kit-already-made-for-you)
- [Notes for the AI](#notes-for-the-ai)
- [Checklist](#checklist)

## The format

| Step | What it does | In the film |
| --- | --- | --- |
| **1. A strange rule** | One sentence that makes people wait for somebody to break it | "In this server, you never wake the scripter." |
| **2. Trouble** | Somebody breaks it, loudly | A whole army shows up and yells at him |
| **3. One tiny move** | The hero does almost nothing. He doesn't stand up, he doesn't fight | He presses ENTER |
| **4. A giant answer** | The smaller the move, the bigger the answer | The army turns to petals, and so does everything behind it |
| **5. The loop** | The last sentence runs into the first one | "...you never wake the" → "In this server..." |

Steps 2 to 4 repeat, and every round is bigger: an army, then a sword, then a mountain with a face. Put one small, silly object in it that is never explained. Here it is a rubber duck.

## Make your first shot

You need Python 3.13 and FFmpeg. Run this in `kit/one_tap_aura`:

```text
pip install bpy==5.3.1
python reel.py list                         all 33 shots
python reel.py s09 25 8 40 40               one small test picture, no graphics card needed
python reel.py s09 75 32                    the finished shot, 810 x 1440
```

Already have Blender 5.3? Use it instead of `bpy`: `blender -b --python-exit-code 1 -P reel.py -- s09 25 8 40 40`.

Then open [`starter.py`](../kit/one_tap_aura/starter.py). It is one finished shot of a new episode, *Never touch the red lever*, with a different hero. The five things to change are marked 1 to 5: hero, strange thing, sky and place, acting, light and camera.

<img src="images/one-tap-aura-starter.jpg" width="300" alt="The starter shot: a blue-haired hero in a green hoodie reaches for a red lever next to a sign that says do not touch">

```text
python starter.py lever 25 8 50 50
```

## Render on Google Colab

The film is 1,836 pictures. That is a lot for one graphics card at home, so borrow one in your browser.

1. Open [`colab.ipynb` in Colab](https://colab.research.google.com/github/Soovier/soovwrld-ultimate-animation-kit/blob/main/kit/one_tap_aura/colab.ipynb), or make a new notebook and paste [`colab_cell.txt`](../kit/one_tap_aura/colab_cell.txt).
2. **Runtime → Change runtime type → pick a GPU → Save.**
3. Press play. `colab_job.py` renders several shots at once and joins them into `film.mp4`. Finished pictures are skipped, so you can press play again after a break.

**Measured on December 30, 2026:** all 1,836 pictures at 810 x 1440 with 32 samples took 60 minutes on an NVIDIA L4, four shots at a time. That is 1.95 seconds per picture. It used about 2.7 compute units on a paid plan. The setup before it took half a minute.

The free plan usually offers a smaller card (T4), and free time is limited and never guaranteed. Start with one shot: `python colab_job.py reel.py s09`.

## Prompts to copy

Your first film, in Claude Code or Codex:

```text
/soovwrld-ultimate-animation-kit Use the One-Tap Aura style.

The rule: in this server, you never touch the red lever
The hero plus one funny object: a sleepy mechanic with a sandwich
The tiny move: he pulls it with one finger
The ending: it only turns on the coffee machine

Show me the script and the test pictures first, and wait for my yes.
```

Keep the last sentence. Without it, the AI may render for an hour before you see the first picture.

More rules to steal: *The shop cat is the strongest player. Nobody skips the tutorial. Don't ask the old man why he's level 1.*

## The fix formula

**The second, what you see, what you want.** The AI changes only that, and everything else stays the same.

| Instead of | Say |
| --- | --- |
| "Make the fight better" | "At 45 seconds, the fist stops too high. Bring it down on the camera." |
| "It looks fake" | "At 12 seconds, his hand is above the key. The finger has to touch it." |
| "Too dark" | "At 6 seconds, the knight's face is black. Move the sun to his left." |
| "Boring ending" | "At 55 seconds, hold on his face half a second longer before he falls asleep." |

![The first test and the fixed shot next to each other](images/one-tap-aura-fix.jpg)

## The look

- **Real light, toy shapes.** Rounded boxes with cloth, metal and stone surfaces, lit like a movie. `CLAY=1` before the command shows a shot as plain grey shapes. If it reads like that, it works.
- **One sky per chapter.** `gold` for calm, `storm` when the sword comes, `doom` for the boss. Change the sky when the story changes, never in the middle of a beat.
- **Camera low, hero small.** Behind the desk, looking up. The desk stays in the picture, so the viewer always knows how big the thing in the sky is.
- **Something always moves.** Petals, embers, a cape, breathing. `petals(...)`, `embers(...)`, `K.cape(...)`, `sleep(t)`.
- **Slow, then sudden.** `ss` starts and stops softly, `out` starts fast and settles, `jolt` is a shake that dies out.

| Piece | Where |
| --- | --- |
| Hero, knight, villager, soldiers | `cast.Scripter`, `Knight`, `Villager`, `soldier` |
| Titan and giant sword | `foes.Titan`, `foes.Sword` |
| Town, desk with a light-up keyboard, trees, mountains | `world.Town`, `Desk`, `trees`, `mountains` |
| Skies, haze, sun | `look.world`, `haze`, `sun` |
| Petal swarm, dust, shock ring, selection box, planet, stars | `fx.Swarm`, `Dust`, `Shock`, `selection`, `planet`, `stars` |
| Cloth, metal, stone, glow | `look.paint(...)`, `look.light_mat(...)` |

## Hero, faces and acting

`Scripter()` is the SxS Scripting host, here to practice with. For a video you publish, make your own. New colors already make someone else:

```python
h = Scripter(hoodie='1f6f5c', lining='ffe9b8', mask='2b2140', pants='2a2f45', sole='ffb01f', hair=('12203a', '1f5fae', '43b4ff', 'd6f4ff'))
```

![One rig, four heroes, and the knight, the villager and the titan](images/one-tap-aura-cast.jpg)

- `h.face(0, 'flat', 'line')` sets eyes and mouth on a picture number. Faces snap, they never slide.
- Eyes: `cool` `flat` `open` `wide` `fear` `mad` `shut` `joy` `squeeze` `up` `left` `right` `down` `tired` `lock` `raise`
- Mouths: `grin` `big` `line` `smirk` `sad` `o` `scream` `talk1` `talk2` `talk3` `wobble` `grit` `smile` `dot` `laugh` `none`
- `handto(P, 'R', point, turn)` puts the index fingertip on a point. The elbow finds its own way.
- **The hero underreacts, everybody else overreacts.** Knights yell, villagers shake, he says "Five more minutes."

## Mistakes this kit already made for you

![Three first tests and how they look now](images/one-tap-aura-mistakes.jpg)

| It went wrong | Why | Do this |
| --- | --- | --- |
| The finger never reached the key | He sat upright, or even leaned back, so the arm was too short | Bend the back forward first, then the arm. Look at a close-up of the contact |
| Lava turned white | The glow was so strong that the color was lost | Lower the power until you can still name the color |
| The square was in the dark | The sun stood behind the houses | Sun from the side, about 60 degrees, and a soft light on the face |
| The sword looked like a stick | The camera saw its narrow side | Turn the broad side to the camera and check three pictures of the spin |
| The fist stopped in the air | It was aimed too high | Aim big hits just under the lens |
| "One finger up" looked rude | The camera saw the hand from the side, so only one finger stood out | Turn the inside of the hand to the camera, so the other fingers are visible. `UPR` in `reel.py` is that hand |

## Notes for the AI

- Copy `kit/one_tap_aura/` into the project and work there. Start from `starter.py`, read `reel.py` for bigger examples.
- First the script, the shot list and one test picture per shot. Show them to the user and **wait for a yes**. Then render.
- A shot is a function with `@shot(seconds)`. It builds the set, then calls `sh.play(body, act, place, turn)`, `body.face(...)` and `sh.shot(path, lens, shake, focus, fstop)`. Every function gets `t` in seconds and must give the same answer for the same `t`, because pictures are rendered out of order.
- Characters look at minus y. `SEAT` is the chair, `reachkeys(W)` puts both hands on the keyboard, `PRESS` holds how far a key is down.
- `python FILE SHOT size samples first last every folder`. Open the first, middle and last picture of every shot, and one in the middle of every fast move. Fix, then render again with `AGAIN=1`.
- Finished settings: size 75, 32 samples. A test picture at size 25 with 8 samples takes a few seconds on 4 processor cores, plus up to 20 seconds to build the town.
- Never promise a render time. Render ten pictures, then calculate.
- There is no sound in this folder. The film's voices and some of its effects were made with ElevenLabs, and its music is "aura eyes remastered" by BRUTAL & MOG. None of it is included, so use your own voices and a song you may use.
- `logo.ttf` is a cut-down Kanit ([Open Font License](../kit/one_tap_aura/logo-font-OFL.txt)) for the letters in the scenes.

## Checklist

- [ ] The rule is said in the first two seconds
- [ ] The hero's move is smaller than you think it should be
- [ ] Fingers and feet touch what they are supposed to touch
- [ ] Glowing things still have a color
- [ ] The sun comes from the side, faces are readable
- [ ] Blades and logos show their broad side
- [ ] Every character was checked from the front, both sides and the back
- [ ] No picture without something moving
- [ ] The last sentence runs into the first
- [ ] Your own hero, rule, place and words
