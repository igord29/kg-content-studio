"""Racket-hit candidates from sound: python3.13 hits.py <video> [thr] [offset]. Only hints: the next courts make the same sounds."""
import subprocess, sys, numpy as np
def hits(p, thr=3.5, off=0.0):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop, n = 160, 512; fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    M = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(n, 1 / 16000)
    e = np.maximum(np.diff(M[:, (f > 1000) & (f < 6000)], axis=0), 0).sum(1); e = (e - np.median(e)) / (np.std(e) + 1e-9)
    pk = [(i / 100, float(e[i])) for i in range(5, len(e) - 5) if e[i] >= thr and e[i] == e[i - 5:i + 6].max()]
    out = []
    for t, v in pk:
        if out and t - out[-1][0] < 0.35:
            if v > out[-1][1]: out[-1] = (t, v)
        else: out.append((t, v))
    return [(t + off, v) for t, v in out]
if __name__ == '__main__':
    off = float(sys.argv[3]) if len(sys.argv) > 3 else 0
    print(' '.join(f'{t:.2f}({v:.0f})' for t, v in hits(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 3.5, off)))
