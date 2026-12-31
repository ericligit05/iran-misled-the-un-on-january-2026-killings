"""Locate a fixed yellow sign and the adjacent high-contrast gate edge in a published clip.
Only checks geometry within this camera's visible interval, not before or after it.
"""

import csv
import subprocess
import sys

import numpy as np

cmd = [
    "ffmpeg",
    "-loglevel",
    "error",
    "-threads",
    "1",
    "-i",
    sys.argv[1],
    "-map",
    "0:v",
    "-an",
    "-pix_fmt",
    "rgb24",
    "-f",
    "rawvideo",
    "-",
]
with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(
        "frame time signX signY topY leftX rightX left_relative right_relative width signWidth windowRight windowSpan".split()
    )
    for n in range(366):
        img = np.frombuffer(proc.stdout.read(1920 * 1080 * 3), np.uint8).reshape(
            1080, 1920, 3
        )
        if n % 3 or n > 255:
            continue
        t = img[420:970, 600:1800].astype("i")
        mask = (
            (t[:, :, 0] > 180)
            & (t[:, :, 1] > 160)
            & (t[:, :, 2] < 108)
            & (t[:, :, 0] - t[:, :, 2] > 125)
        )
        if mask.sum() < 3500:
            continue
        a, b = np.where(mask)
        sx, sy = int(np.median(b)) + 600, int(np.median(a)) + 420
        if sy + 155 >= 1080 or sx + 412 >= 1920:
            continue
        g = img[:, :, 1].astype("f")
        z = g[sy + 62 : min(sy + 172, 1080), sx - 132 : sx + 248].mean(1)
        yy = sy + 62 + int(np.argmax(z[6:] - z[:-6])) + 3
        z = g[yy + 22 : min(yy + 100, 1080), sx - 320 : sx + 420].mean(0)
        if yy + 43 >= 1080:
            continue
        changes = z[10:] - z[:-10]
        l = sx - 320 + int(np.argmax(changes[8:191])) + 13
        r = sx - 320 + int(np.argmin(changes[556:725])) + 561
        wr = g[yy - 47 : yy - 14, r - 1025 : r - 935].mean(0)
        # Last dark-to-light crossing toward the yellow plaster, not the internal window divider.
        wx = r - 1025 + int(np.flatnonzero(wr < 155)[-1]) + 1
        assert (wr[-4:].mean() > 180) and 0 < wx < r

        w.writerow(
            [
                n,
                f"{n / 30:.2f}",
                sx,
                sy,
                yy,
                l,
                r,
                l - sx,
                r - sx,
                r - l,
                round(
                    np.median([np.ptp(np.flatnonzero(v)) for v in mask if v.sum() > 70])
                ),
                wx,
                r - wx,
            ]
        )
    assert proc.stdout.read() == b""

    if proc.wait():
        raise RuntimeError("video decode failed")
