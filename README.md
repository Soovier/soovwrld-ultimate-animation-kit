# Roblox Story

A free kit for **Claude Code**. You write one sentence that can't be true, Claude makes the film: heroes, world, camera, voices, captions, sound. You never open Blender or an editing program. Claude writes code, and Blender's engine turns it into pictures in the background. No video generator. Part of the [SoovWrld Ultimate Animation Kit](https://github.com/Soovier/soovwrld-ultimate-animation-kit), and it works on its own.

**[Watch the tutorial](https://youtu.be/3tahJLVlBF8)** · **[Watch the film](https://www.youtube.com/shorts/dwsympqJP0M)** · **[Discord](https://discord.com/invite/h2ENNpgpyf)**

[![Return to Sender](pictures/return-to-sender.jpg)](https://youtu.be/3tahJLVlBF8)

## Start

1. Get the kit. One of these is enough:
   - **Ask Claude Code:** `Install this skill for me: https://github.com/Soovier/soovwrld-ultimate-animation-kit/tree/roblox-story`
   - **Mac and Linux:** `git clone --depth 1 -b roblox-story https://github.com/Soovier/soovwrld-ultimate-animation-kit ~/.claude/skills/roblox-story`
   - **Windows, PowerShell:** `git clone --depth 1 -b roblox-story https://github.com/Soovier/soovwrld-ultimate-animation-kit "$HOME\.claude\skills\roblox-story"`
   - **No git:** [download roblox-story.zip](https://github.com/Soovier/soovwrld-ultimate-animation-kit/raw/roblox-story-zip/roblox-story.zip), unpack it, and put the folder `roblox-story` into `.claude/skills` in your home folder (Windows: `C:\Users\YOU\.claude\skills`).
2. Open Claude Code and type

   ```
   /roblox-story
   ```

3. Answer five questions. Then say:

   > Show me the script first, and wait for my yes.

The green Code button on this page works too, but its folder is called `soovwrld-ultimate-animation-kit-roblox-story`. Rename it to `roblox-story`.

No Claude Code? In the Claude app click Plugins in the sidebar, Add, Upload plugin, and choose [roblox-story.zip](https://github.com/Soovier/soovwrld-ultimate-animation-kit/raw/roblox-story-zip/roblox-story.zip). (If your sidebar says Customize: Customize, Skills, +, Create skill, Upload a skill.) Code execution has to be on in the settings. Claude can write the story, the shots and the sounds there. The pictures need Claude Code on your computer, or the notebook below.

## What you need

| For | You need |
|---|---|
| story and script | Claude |
| small tests | Python 3.13, ffmpeg, `pip install -r requirements.txt` |
| the film | a good graphics card, or the notebook below |
| voices | [VoiceStudio](https://github.com/debpalash/VoiceStudio) with the model VoxCPM2, or your own voice |

## Try it

```
pip install -r requirements.txt
python render.py starter --test
```

You get a sheet with one picture of every shot of the starter film, *My Shadow Came Home Before I Did*.

![Starter film](pictures/starter.jpg)

Then make it yours: copy `films/starter/`, change the five lines of the story card, and go through the seven stops in `SKILL.md`.

## No strong graphics card?

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Soovier/soovwrld-ultimate-animation-kit/blob/roblox-story/colab/Render_on_Colab.ipynb)

The notebook renders your film on a rented graphics card. Google decides which cards there are on a day. The fast ones, like the L4 this kit was tested on, need a paid plan or computing units.

## In this folder

| | |
|---|---|
| `SKILL.md` | what Claude reads |
| `guide/` | one page for every stop: story, cast, world, voices, camera, rendering, cutting. Also good to read without Claude. |
| `films/` | the starter film and Return to Sender, complete with script, shots, voices and sounds |
| `studio/` | the engine |
| `tools/` | voices, timing, sounds, color |
| `colab/` | render on a rented graphics card |

## Tested, and not tested

Tested on 1 January 2027: Linux with Python 3.13 and bpy 5.3.1, on a plain processor and on a Google Colab L4. The starter film was made from this folder, from the first test picture to the finished video. Return to Sender was made with the same code while the kit was being written. From this folder two of its shots were rendered again as a check, and all 45 went through `cut.py` at half size.

**Not tested yet:** Windows and Mac, graphics cards from AMD, Intel and Apple, the upload in the Claude app, the upload and download windows of the notebook, the VoiceStudio app itself (its model VoxCPM2 was used directly), films longer than two minutes. If something breaks, paste the message into Claude, it can read all the code here.

## Thanks

The idea to study this kind of story came from the videos of **Tsumazi** on Instagram ([@stickman.deadzone](https://www.instagram.com/stickman.deadzone)). Go and watch them, they are great. None of their pictures, characters, sounds or course material is in this kit.

Licence: `LICENSE.md`. In short: use it, change it, earn money with your films.
