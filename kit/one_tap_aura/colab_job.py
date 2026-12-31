"""Render on Google Colab, several shots at once. Works on any computer with an NVIDIA card too.

python colab_job.py                          the whole film (reel.py), 33 shots
python colab_job.py reel.py s09,s10          only these shots
python colab_job.py starter.py               every shot of your own file

Extras behind it: --size 75 (percent of 1080 x 1920), --samples 32, --together 4, --last 10 (only the first ten pictures),
--cpu (without a graphics card, very slow). Finished pictures are skipped, so you can stop and start it again.
Each shot becomes clips/SHOT.mp4, and all of them together film.mp4 (without sound).
"""
import argparse, concurrent.futures as cf, glob, os, re, subprocess, sys, time

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('file', nargs='?', default='reel.py'); p.add_argument('shots', nargs='?', default='')
p.add_argument('--size', type=int, default=75); p.add_argument('--samples', type=int, default=32); p.add_argument('--together', type=int, default=0)
p.add_argument('--last', type=int, default=9999); p.add_argument('--cpu', action='store_true'); a = p.parse_args()
os.chdir(os.path.dirname(os.path.abspath(__file__)))

try: card, memory = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True).stdout.splitlines()[0].rsplit(',', 1)
except (OSError, subprocess.CalledProcessError, IndexError): card, memory = '', '0'
if not card and not a.cpu: sys.exit('No graphics card here. In Colab: Runtime, Change runtime type, pick a GPU, Save. Then run this again.')
together = a.together or (1 if not card else max(1, min(4, int(memory) // 5000)))          # one shot needs up to 5 GB on the card
out = subprocess.run([sys.executable, a.file, 'list'], capture_output=True, text=True)
length = {k: int(v) for k, v in re.findall(r"'(\w+)': (\d+)", out.stdout)}
if not length: sys.exit(out.stdout + out.stderr)
names = [s for s in a.shots.split(',') if s] or list(length); wrong = [s for s in names if s not in length]
if wrong: sys.exit(f'No shot named {", ".join(wrong)}. There are: {", ".join(length)}')
folder = 'frames_' + os.path.splitext(os.path.basename(a.file))[0]; [os.makedirs(d, exist_ok=True) for d in (folder, 'clips', 'logs')]
need = sum(min(length[s], a.last) for s in names); start = time.time()
have = lambda: sum(len(glob.glob(f'{folder}/{s}_*.png')) for s in names); before = have()
print(f'{len(names)} shots, {need} pictures, {before} finished already. {card or "CPU"}, {together} at a time.', flush=True)

def one(s):
    n = min(length[s], a.last); log = f'logs/{s}.txt'
    with open(log, 'w') as f: subprocess.run([sys.executable, a.file, s, str(a.size), str(a.samples), '1', str(n), '1', folder], stdout=f, stderr=subprocess.STDOUT)
    if len(glob.glob(f'{folder}/{s}_*.png')) < n: print(f'{s} did not finish. The end of {log}:\n' + open(log).read()[-600:], flush=True); return False
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', '1', '-i', f'{folder}/{s}_%04d.png', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'clips/{s}.mp4'], check=True)
    k = have(); m = (time.time() - start) / 60; left = m / max(1, k - before) * (need - k); print(f'{s} done. {k} of {need} pictures, {m:.0f} minutes so far, about {left:.0f} to go.', flush=True); return True

with cf.ThreadPoolExecutor(together) as pool: ok = list(pool.map(one, names))
if all(ok):
    with open('clips/list.txt', 'w') as f: f.writelines(f"file '{s}.mp4'\n" for s in names)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', 'clips/list.txt', '-c', 'copy', 'film.mp4'], check=True)
    made = have() - before; m = (time.time() - start) / 60
    print(f'film.mp4 is ready. {made} new pictures in {m:.1f} minutes' + (f', {60 * m / made:.2f} seconds each.' if made else '.'))
else: sys.exit('Some shots did not finish. Run this again: finished pictures are kept.')
