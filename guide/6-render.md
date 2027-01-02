# 6. Rendering

Always small first: `--test` (one picture of every shot), then `--draft` (small and moving), then one shot in full quality, then the film.

## On your own computer

You need Python 3.13 and ffmpeg.

```
pip install -r requirements.txt
python render.py starter --test
```

Graphics cards from NVIDIA, AMD, Intel and Apple are used if Blender knows them, otherwise the processor does the work. That is fine for tests and slow for a film. `bpy` exists for Windows, Linux and Macs with an Apple chip.

## On Google Colab

Open the notebook [with this link](https://colab.research.google.com/github/Soovier/soovwrld-ultimate-animation-kit/blob/roblox-story/colab/Render_on_Colab.ipynb) and press play from top to bottom. When it asks for a file, press **Cancel upload** to get the free kit from GitHub, or choose your own `roblox-story` folder as a zip to render your film. Choose a graphics card under Runtime, Change runtime type. Google decides which cards there are on a day, nothing is guaranteed, and the fast ones, like the L4 used here, need a paid plan or computing units.

Measured on the card L4, five shots side by side: **about one and a half seconds for a picture** in 1080 x 1920 with 20 samples. Return to Sender has 2,422 pictures, that is a little more than an hour. The starter film, 380 pictures with four shots side by side, took 14 minutes.

- Save often. Colab can take the machine away. Finished pictures are kept, so the same command goes on where it stopped, but only as long as the machine lives: download the clips.
- Stop the machine when you are done: Runtime, Disconnect and delete runtime.

## Quality

- 20 samples are enough, Blender's denoiser cleans the rest. 32 took twice as long and looked the same.
- Flicker in smoke or hair: `--samples 40` for that shot only.
- Changed something? `python render.py FILM s07 --again`.
