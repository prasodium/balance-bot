"""Writes a trained network as C++ for the robot:  python export.py  ->  ../firmware/lib/brain/cnn_policy.h"""
import argparse, os
import numpy as np
from brain import FOLDER, HERE


def write(path=os.path.join(HERE, "cnn.npz"), out=os.path.join(FOLDER, "cnn_policy.h")):
    z = dict(np.load(path)) if path else None
    num = lambda v: (f"{v:.8g}" if any(c in f"{v:.8g}" for c in ".en") else f"{v:.8g}.0") + "f"
    arr = lambda n: f"static const float {n}[{z[n].size}] = {{" + ",".join(num(v) for v in z[n].ravel()) + "};\n"
    with open(out, "w", encoding="utf-8", newline="\n") as f: f.write(f'''// Made by simulator/export.py from the trained network ({sum(v.size for v in z.values())} numbers). Don't edit it by hand: train again.
#pragma once
#include <math.h>
{"".join(arr(k) for k in z)}
// seen: 5 signals, last 16 readings, newest last. Returns -1 to 1.
static float cnn_forward(const float seen[5][16]) {{
  float a[8][6], b[32], e[16];
  for (int o = 0; o < 8; o++) for (int t = 0; t < 6; t++) {{
    float v = c1b[o];
    for (int i = 0; i < 5; i++) for (int k = 0; k < 5; k++) v += c1w[(o * 5 + i) * 5 + k] * seen[i][t * 2 + k];
    a[o][t] = v > 0 ? v : 0;
  }}
  for (int o = 0; o < 8; o++) for (int t = 0; t < 4; t++) {{
    float v = c2b[o];
    for (int i = 0; i < 8; i++) for (int k = 0; k < 3; k++) v += c2w[(o * 8 + i) * 3 + k] * a[i][t + k];
    b[o * 4 + t] = v > 0 ? v : 0;
  }}
  for (int o = 0; o < 16; o++) {{ float v = d1b[o]; for (int i = 0; i < 32; i++) v += d1w[o * 32 + i] * b[i]; e[o] = tanhf(v); }}
  float v = d2b[0]; for (int i = 0; i < 16; i++) v += d2w[i] * e[i];
  return tanhf(v);
}}
''')
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--file", default=os.path.join(HERE, "cnn.npz")); print("Wrote", os.path.normpath(write(p.parse_args().file)))
