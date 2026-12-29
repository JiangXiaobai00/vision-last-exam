"""Recompute crossings from a separately obtained WEBKNOSSOS NML. No downloads.

Run with Python 3.11, NumPy and Pillow. This is a provenance check outside
the agent environment. The model receives the CT plates and prompt only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

TASK = Path(__file__).resolve().parents[1]
STATIONS = (32, 64, 96, 160, 192, 224)
ORIGIN = np.array([3997, 1497, 3997])


def volume():
    blocks = []
    for start in range(0, 256, 8):
        with Image.open(TASK / f"environment/assets/ct_{start:03d}.png") as plate:
            pixels = np.asarray(plate)
        assert pixels.shape == (512, 1024) and pixels.dtype == np.uint8
        blocks.append(pixels.reshape(2, 256, 4, 256).transpose(0, 2, 1, 3)
                      .reshape(8, 256, 256))
    data = np.concatenate(blocks)
    assert hashlib.sha256(data.tobytes()).hexdigest() == (
        "80dffe9143521ccce5c2e027041f8c1066e33d2996f33ceac7d7a33c945125cf")
    return data


def read_edges(raw):
    root = ET.fromstring(raw)
    box = root.find(".//userBoundingBox")
    assert np.array_equal([float(box.get("topLeft"+c)) for c in "XYZ"], ORIGIN)
    groups = []
    for obj in root.findall(".//thing"):
        nodes = {p.get("id"): np.array([float(p.get(c)) for c in "xyz"]) - ORIGIN
                 for p in obj.findall("./nodes/node")}
        groups.append([(nodes[e.get("source")], nodes[e.get("target")])
                       for e in obj.findall("./edges/edge")])
    return groups


def crossings(edges, axis, t):
    for p, q in edges:
        if min(p[axis], q[axis]) <= t < max(p[axis], q[axis]):
            w = (t - p[axis]) / (q[axis] - p[axis])
            yield (p + w * (q - p))[[2-axis, 1]]


def separation(groups, target, axis, t, ref):
    result = np.inf
    for i, edges in enumerate(groups):
        if i == target:
            continue
        for p, q in edges:
            if not min(p[axis], q[axis]) <= t <= max(p[axis], q[axis]):
                continue
            u = p[[2-axis, 1]]
            delta = (q-p)[[2-axis, 1]]
            if p[axis] == q[axis]:
                w = np.clip((ref-u) @ delta / max(delta @ delta, 1e-12), 0, 1)
            else:
                w = (t - p[axis]) / (q[axis] - p[axis])
            result = min(result, np.linalg.norm(u + w*delta - ref))
    return result


def verify(raw):
    volume()
    groups = read_edges(raw)
    markers = re.findall(r"^    (F\d+)\s+([XZ])\s+(\d+)\s+(\d+)",
                         (TASK / "instruction.md").read_text(), re.M)
    result, seen = {}, set()
    gaps, offsets, motion, rounding = [], [], [], []
    for key, normal, u, y in markers:
        axis = 0 if normal == "X" else 2
        marker = np.array([int(u), int(y)])
        distance, ident = min((np.linalg.norm(xy-marker), i)
                              for i, edges in enumerate(groups)
                              for xy in crossings(edges, axis, 128))
        assert ident not in seen and distance <= 3.5
        seen.add(ident)
        offsets.append(distance)
        row = []
        for t in STATIONS:
            (xy,) = crossings(groups[ident], axis, t)
            integer = np.rint(xy).astype(int)
            row.append(integer.tolist())
            rounding.append(np.linalg.norm(integer-xy))
            gaps.append(separation(groups, ident, axis, t, integer))
            for z in range(t-2, t+3):
                (near,) = crossings(groups[ident], axis, z)
                motion.append(np.linalg.norm(near-xy))
        result[key] = row
    assert len(seen) == len(result) == 14
    assert max(motion) <= 3.25 and max(rounding) < .71 and min(gaps) > 17
    assert result == json.loads((TASK / "tests/gt.json").read_text())
    print("Verified 14 distinct traces and 84/84 rounded intersections.")
    print(f"Max marker error {max(offsets):.4f}, local motion {max(motion):.4f}, "
          f"rounding {max(rounding):.4f}, min other-trace gap {min(gaps):.4f} voxels.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the verification checks are enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nml", help="Path to the original NML, or '-' for standard input")
    arg = parser.parse_args()
    verify(sys.stdin.buffer.read() if arg.nml == "-" else Path(arg.nml).read_bytes())
