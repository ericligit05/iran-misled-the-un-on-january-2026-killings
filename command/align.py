"""Locate excerpts in recordings. Requires Python 3.10+, NumPy and FFmpeg."""
import argparse
from pathlib import Path
import subprocess
import numpy as np


def envelope(path):
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-filter_threads', '1',
        '-i', str(path), '-vn', '-af', 'highpass=f=280', '-ar', '4000',
        '-ac', '1', '-f', 'f32le', '-'
    ])
    x = np.frombuffer(raw, dtype='<f4')
    chunks = x[:(len(x) // 80) * 80].reshape(-1, 80)
    return np.log(1e-8 + np.abs(chunks).sum(axis=1, dtype=np.float64))


def locate(source, excerpt, start, seconds):
    n = round(seconds * 50)
    idx = round(start * 50)
    if n < 2 or len(source) < n or idx < 0 or idx+n > len(excerpt):
        raise ValueError('Window outside the recording')
    block = excerpt[idx:idx+n]
    block = block - np.mean(block)
    if np.linalg.norm(block) < 1e-8:
        raise ValueError('No variation in excerpt')
    def totals(x):
        cs = np.cumsum(np.r_[0.0, x])
        return cs[n:] - cs[:-n]
    variance = totals(source**2) - totals(source)**2 / n
    denom = np.sqrt(np.maximum(variance, 0)) * np.linalg.norm(block)
    r = np.divide(np.correlate(source, block, mode='valid'), denom,
                  out=np.full_like(denom, -np.inf), where=denom > 1e-8)
    i = int(np.argmax(r))
    if not np.isfinite(r[i]):
        raise ValueError('No usable window')
    return i / 50, r[i]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('excerpt', type=Path)
    parser.add_argument('--starts', nargs='+', type=float, default=[1, 9, 17])
    parser.add_argument('--seconds', type=float, default=7)
    args = parser.parse_args()
    original, part = envelope(args.reference), envelope(args.excerpt)
    print('excerpt_start,reference_start,offset,pearson_r')
    for t in args.starts:
        at, r = locate(original, part, t, args.seconds)
        print(f'{t:.2f},{at:.2f},{at-t:.2f},{r:.4f}')


if __name__ == '__main__':
    main()
