"""voices.py: speaks every line of a film with the free voice model VoxCPM2 (the same model that VoiceStudio uses).

    python tools/voices.py FILM                      invent the voices from the descriptions in story.py, then speak every line
    python tools/voices.py FILM --only m3,m4         speak some lines again
    python tools/voices.py FILM --seed 2             another take, kept next to the first one
    python tools/voices.py FILM --design             only invent the voices, so you can listen first

You do not need this script if you use the VoiceStudio app: describe a voice there, speak the lines, and save every line
as films/FILM/voices/ID.wav (ID is the first word of a line in story.py, for example m1.wav).

Install (its own environment is best, the model needs about 7 GB of memory and downloads about 5 GB once):
    python -m venv voice && voice/bin/pip install voxcpm soundfile        Windows: voice\\Scripts\\pip
VoxCPM2 is licensed Apache-2.0, so its voices may be used in videos that make money.
"""

import argparse, importlib.util, os, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def story(film):
    f = os.path.join(HERE, "films", film, "story.py")
    if not os.path.exists(f):
        sys.exit(f"{f} is missing")
    s = importlib.util.spec_from_file_location("story", f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("--only")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--design", action="store_true")
    p.add_argument("--model", default=os.environ.get("VOXCPM_MODEL", "openbmb/VoxCPM2"))
    a = p.parse_args()
    S = story(a.film)
    try:
        import numpy as np, soundfile as sf, torch
        from voxcpm import VoxCPM
    except ImportError as e:
        sys.exit(f"{e.name} is missing. See the install lines at the top of tools/voices.py, or use the VoiceStudio app.")
    out = os.path.join(HERE, "films", a.film, "voices")
    os.makedirs(out, exist_ok=True)
    t = time.time()
    model = VoxCPM.from_pretrained(a.model, load_denoiser=False)
    rate = model.tts_model.sample_rate
    print(f"model ready in {time.time() - t:.0f} s", flush=True)

    def say(name, text, seed, **k):
        f = os.path.join(out, name + ".wav")
        if not a.only and any(os.path.exists(os.path.join(out, name + e)) for e in (".wav", ".ogg")):
            return  # it is there already, delete the file to speak it again
        t = time.time()
        torch.manual_seed(seed)
        np.random.seed(seed)
        x = np.asarray(
            model.generate(text=text, cfg_value=2.0, inference_timesteps=10, max_len=min(4096, max(200, len(text) * 6)), retry_badcase=False, **k),
            "f4",
        ).squeeze()
        sf.write(f, x, rate, subtype="PCM_24")
        print(f"{name}.wav  {len(x) / rate:.1f} s of speech in {time.time() - t:.0f} s", flush=True)

    take = "" if a.seed == 1 else f"_take{a.seed}"
    for who, c in S.CAST.items():  # one longer sample per hero: every line is spoken in exactly this voice
        if not a.only:
            say(f"_{who}", f"({c['voice']}){c['sample']}", 22)
    if a.design:
        print("Listen to the files that start with _ in", os.path.relpath(out), "and change the description in story.py until you like them.")
        return
    for i, (line, who, text, how) in enumerate(S.LINES):
        if a.only and line not in a.only.split(","):
            continue
        sample = next(os.path.join(out, f"_{who}" + e) for e in (".wav", ".ogg") if os.path.exists(os.path.join(out, f"_{who}" + e)))
        say(line + take, (f"({how})" if how else "") + text, a.seed * 101 + i, reference_wav_path=sample)
    print(f"next: python tools/timeline.py {a.film}")


if __name__ == "__main__":
    main()
