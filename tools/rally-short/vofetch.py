"""Voice lines -> trimmed 48 kHz wavs + word timings. usage: python3.13 vofetch.py <vo_dir> key=/abs/line.mp3 ...
Each wav has its silence trimmed and 40 ms lead; words.json holds faster-whisper word times (the builder shows the script's own words)."""
import subprocess, json, sys, os, numpy as np
from faster_whisper import WhisperModel
d = sys.argv[1]; os.makedirs(d, exist_ok=True)
A = dict(a.split('=', 1) for a in sys.argv[2:])
af = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.02,adelay=40:all=1,apad=pad_dur=0.12"
m = WhisperModel('base.en', device='cpu', compute_type='int8')
wp = f'{d}/words.json'; W = json.load(open(wp)) if os.path.exists(wp) else {}
for k, a in A.items():
    a = a[5:] if a.startswith('file:') else a
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-af', af, '-ar', '48000', f'{d}/{k}.wav'], check=True)
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{d}/{k}.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, word_timestamps=True, language='en')
    W[k] = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{d}/{k}.wav'], capture_output=True, text=True).stdout)
    print(k, round(dur, 2), ' '.join(x[2] for x in W[k]))
json.dump(W, open(wp, 'w'))
