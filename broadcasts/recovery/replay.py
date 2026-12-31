"""Verify the five seconds repeated in Eyewitness using the two archived excerpts."""
import argparse
import hashlib
import re
import subprocess
from pathlib import Path

import numpy as np


def frames(path, digest, start):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != digest:
        raise ValueError(f"{path.name} differs from the indexed copy")
    # Allow 4 further frames to compute motion at the end of the interval.
    vf = f"select='gte(t,{start - 0.002})',scale=144:80:flags=area,format=gray,showinfo"
    result = subprocess.run(
        ["ffmpeg", "-v", "info", "-threads", "1", "-copyts", "-ss", str(start-3),
         "-i", str(path), "-map", "0:v:0", "-an", "-vf", vf, "-frames:v", "154",
         "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
        capture_output=True, check=True,
    )
    log = result.stderr.decode()
    clock = re.search(r"config in time_base: (\d+)/(\d+)", log)
    pts = re.findall(r"pts:\s*(-?\d+) pts_time:", log)
    times = np.asarray(pts[:154], dtype=float) * int(clock[1]) / int(clock[2])
    if not np.allclose(times, start + np.arange(154) / 30, atol=0.001, rtol=0):
        raise ValueError("Unexpected frame times")
    data = np.frombuffer(result.stdout, dtype=np.uint8).reshape(154, 80, 144)
    return data[:, 10:62, 15:128].astype(float)


def correlation(a, b):
    def center(x):
        x = x.reshape(len(x), -1)
        x = x - x.mean(axis=1, keepdims=True)
        return x / np.linalg.norm(x, axis=1, keepdims=True)
    return (center(a) * center(b)).sum(axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("news", type=Path, help="13 January excerpt beginning at 25:00")
    parser.add_argument("studio", type=Path, help="Eyewitness excerpt beginning at 08:00")
    args = parser.parse_args()
    a = frames(args.news, "8a44c54a0243729f1ca9999a9256693b7aefb5efbd32bba4bb71de8a338e76bf", 107.156)
    b = frames(args.studio, "f06164b19cdea686ce4aedde4dc1fb4488c9e29696066302bb3ed57e9525173f", 634.0)
    still = correlation(a[:150], b[:150])
    motion = correlation(a[4:] - a[:-4], b[4:] - b[:-4])
    print(f"Brightness correlation above 0.90 in {sum(still > .90)} of 150 pairs")
    print(f"Median correlation of changes over four frames {np.median(motion):.3f}")
    for shift in (-30, 0, 30):
        other = correlation(a[30:120], b[30+shift:120+shift])
        print(f"Central three seconds at offset {shift:+d} frames, median {np.median(other):.3f}")


if __name__ == "__main__":
    main()
