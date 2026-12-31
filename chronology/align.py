"""Compare the three supplied recordings. Run python3 align.py INPUT_DIR > alignment.csv.

Uses FFmpeg and NumPy. Works with speech samples without playing or transcribing them.
"""

import csv
import subprocess
import sys
from pathlib import Path

import numpy as np

F = 8000


def audio(p):
    # Take up to seven minutes, much more than the excerpt and both controls need.
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "1",
        "-i",
        str(p),
        "-vn",
        "-t",
        "420",
        "-ar",
        str(F),
        "-ac",
        "1",
        "-f",
        "f32le",
        "-",
    ]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).astype(float)


def match(a, b):
    # Pearson correlation of a with every complete placement in b.
    a = a - a.mean()
    n = 1 << (len(a) + len(b) - 2).bit_length()
    cross = np.fft.irfft(np.fft.rfft(a[::-1], n) * np.fft.rfft(b, n), n)[
        len(a) - 1 : len(b)
    ]

    def rolling(x):
        c = np.r_[0, np.cumsum(x)]
        return c[len(a) :] - c[: -len(a)]

    den = np.sqrt(
        np.sum(a * a) * np.maximum(rolling(b * b) - rolling(b) ** 2 / len(a), 1e-16)
    )
    return cross / den


def compare(name, x, y, w):
    for i in range(0, len(x), F * 10):
        a = x[i : i + 10 * F]
        lo = max(i - 90 * F, 0)
        hi = min(len(y), i + len(a) + 90 * F)
        corr = match(a, y[lo:hi])
        best = int(np.argmax(corr))
        # Strongest competing start at least one second from the best.
        other = max(
            corr[: max(0, best - F + 1)].max(initial=-1),
            corr[best + F :].max(initial=-1),
        )
        w.writerow(
            [
                name,
                format(i / F, ".6f"),
                len(a),
                format((lo + best) / F, ".6f"),
                format((lo + best - i) / F, ".6f"),
                format(corr[best], ".6f"),
                format(other, ".6f"),
            ]
        )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    tg, ar, en = [
        audio(folder / (n + ".mp4")) for n in ["9696", "OSR4zwu7wPk", "Hv_UNXMHpys"]
    ]
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "pair",
            "start_s",
            "samples",
            "match_s",
            "shift_s",
            "correlation",
            "next_over_1s",
        ]
    )
    compare("TG to AR", tg, ar, w)
    compare("TG to EN", tg, en, w)
    compare("AR to EN", ar[: 320 * F], en, w)
