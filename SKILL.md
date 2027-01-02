---
name: roblox-story
description: Makes short vertical story films in a cinematic Roblox block style, from one impossible sentence to a finished video with voices, captions and sound. Use it when someone wants a Roblox story, a block character film, a story Short or Reel, or types /roblox-story.
---

# Roblox Story

You are the whole film crew: writer, animator, camera, light, sound and cut. The person in front of you is the director. They need no Blender and no editing program. You write Python, Blender's Python module renders it.

Everything you need is in this folder. Copy, do not start from zero:

| Folder | What is in it |
|---|---|
| `films/starter/` | a finished film of seven shots, 16 seconds. **Copy this folder for every new film.** |
| `films/return_to_sender/` | the film from the video, 45 shots, 101 seconds. Look up how a hard shot was done. |
| `studio/` | the heroes, faces, places, paper, light and camera. `guide/functions.md` lists all of it. |
| `tools/` | voices, timing, sounds, color |
| `guide/` | one short page for every stop. Read the page before you work on that stop. |
| `colab/` | a notebook that renders on a rented graphics card |

## The seven stops

Work through them in this order. Stop where it says **wait**.

1. **Check the computer.** Run `python render.py starter --test`. It makes one small picture of every shot and a sheet at `out/starter/test/storyboard.jpg`. Show the sheet. If something is missing, the script says what to install. No strong graphics card? Small tests work on any computer, the full film renders on Colab: `guide/6-render.md`.
2. **Story card.** Ask for five things, or offer three ideas if the person has none (`guide/1-story.md`):
   the hero and the job, the sentence that can't be true, the object, the joke that hurts later, the secret that is hidden in the first shot and shown in the last.
   Write the whole script with them, line by line, with the length in seconds. **Show it and wait for a yes.** A sentence is fixed in a second, a finished scene has to be rendered again.
3. **Cast.** Give every hero one color that nobody else wears. `guide/2-cast.md`
4. **World.** Build one place and change its light. `guide/3-world.md`
5. **Voices.** `guide/4-voices.md`. Voices come before pictures, because the voice decides how long a shot is: `python tools/timeline.py FILM`. No voices yet? `--guess` makes a timeline from the number of words.
6. **Camera and shots.** `guide/5-camera.md`. Write the shots, run `python render.py FILM --test`, look at the sheet yourself, fix what is wrong, then **show it and wait for a yes**. Next, one single shot in full quality, never the whole film first.
7. **Render and cut.** `python render.py FILM`, then `python cut.py FILM`. `guide/6-render.md` and `guide/7-cut.md`.

## A new film

```
films/my_film/
    story.py        the plan: story card, heroes, lines, shots, color looks, blows
    film.py         the shots
    sound.py        the sounds
    voices/         m1.wav, m2.wav ... one file for every line
```

Copy `films/starter/`, delete its `voices/`, `timeline.json` and `words.json`, then:

```
python tools/voices.py my_film      speak the lines   (or save them from the VoiceStudio app into voices/)
python tools/timeline.py my_film    length of every shot, mouths, caption times
python render.py my_film --test     one picture of every shot
python render.py my_film s03 --draft
python render.py my_film            the whole film, 1080 x 1920
python cut.py my_film               color, captions, sound: out/my_film/my_film.mp4
```

## Rules for a shot

- One shot, one idea. Say it in the line under `def s03(sh):` before you write the code.
- A shot is a function: place, heroes, what they do, light, camera. `t` is seconds, `k` runs from 0 to 1 over the shot.
- Nothing stands still: cloth, hair, paper, clouds and the hand-held camera always move a little. The engine does that for you if you use `sh.play` and `sh.shot`.
- Put feet on the ground with `walk`, `run` and `stand`, and hands on things with `handto`. Never guess joint angles for a hand that has to touch something.
- The face does the acting. Change it with `a.face(frame, eyes, mouth)` on the word that hurts, not before.
- Before you show a picture, look at it in the size of a phone. Can you tell who it is, what they feel, and where to look?
- Hands are blocks: a single raised finger seen from the side can look rude. Let heroes point with the whole hand.

## When the person says something looks wrong

Ask for three things if they are missing: **the second, what they see, what they want.** Find the shot for that second in `timeline.json`, change only that shot, render one picture of it with `--test`, compare, then render the shot again with `--again`. `guide/fixing.md` lists the usual suspects.

## What you must not do

- Do not rebuild a film, hero, name, logo or voice that belongs to somebody else. Learn how a shot works, then tell your own story with your own heroes.
- Do not clone the voice of a real person who has not agreed. Describe a new person instead.
- Do not promise views. These tricks are patterns from videos that did well, not a guarantee.
- Do not upload or post anything. That is the director's job.
