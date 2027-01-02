# 4. The voices

## With VoiceStudio, no code

[VoiceStudio](https://github.com/debpalash/VoiceStudio) is free, open source and runs on your own computer. Nothing is uploaded.

1. Install it and choose the model **VoxCPM2**. Its main model OmniVoice has a licence that does not allow videos that make money. VoxCPM2 has the licence Apache-2.0, which does.
2. Design a voice: **describe a person, do not pick a name.** Age, body, mood, distance to the microphone, accent.
   *"A young man in his early twenties, soft, warm and a little tired, low close voice, speaking quietly like he is telling a secret at night, natural American accent."*
3. Make three or four voices from the same description, listen with closed eyes and keep the one you believe.
4. Speak every line with this voice. Save it as `films/FILM/voices/m1.wav`, `m2.wav` and so on. The names are the first word of every line in `story.py`.

## With one command

`python tools/voices.py FILM` does the same with the descriptions in `story.py`. The install lines are at the top of the file. It works without a graphics card, about ten seconds for a short line, and needs 7 GB of free memory.

## Make it sound like a person

- Write for the mouth: "I did not" sounds like a robot, "I didn't" sounds like a boy.
- Three dots are a breath. A full stop is a real pause.
- Say how the line is meant, in two or three words: "quiet, determined", "dry, teasing". More words make it worse.
- Two takes with the same settings differ a lot. Record the important lines three times and choose: `--only m3 --seed 2`.
- One-word lines get swallowed. Give them a second word, or record them with the line before and cut.

## Leave silence

The strongest second of Return to Sender has no words in it. Silence is a line in the script, so write it down. In `story.py` it is the number after the lines of a shot.

Then run `python tools/timeline.py FILM`. It measures every voice and decides how long each shot is.
