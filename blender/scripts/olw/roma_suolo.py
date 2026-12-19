# -*- coding: utf-8 -*-
"""The walkable ground of La Mangiatoia (collider only, numpy only). It was one flat 44 x 48 m slab: on a planet of 90 m its
middle lay under the terrain and Gioia sank 13 cm into the floors. This is a sheet with lines every 1.5 m at most, so that it
follows the curve, at the height of what is drawn there (roma_mangiatoia.py): lawn, road, pavements, tunnel, hall, veranda."""
import numpy as np
LAWN, RIM, RAMP = 20.4, .9, .14
#        x0     x1     y0      y1     height
FLOORS = [(-20.4, 20.4, -19.0, -13.2, .040),      # Via dei Due Ponti
          (-20.4, 20.4, -20.2, -19.0, .085),      # pavements
          (-20.4, 20.4, -13.2, -11.6, .085),
          (-1.80, 1.80, -11.9, -2.8, .076),       # entrance tunnel
          (-4.60, 15.8, -3.1, 7.0, .078),         # Sala Grande
          (2.50, 15.9, -10.5, -2.9, .076)]        # veranda
def _lines(edges, step=1.5):
    e = np.unique(np.round(edges, 3)); e = e[np.r_[True, np.diff(e) > .02]]
    return np.concatenate([np.linspace(a, b, int(np.ceil((b - a) / step)) + 1)[:-1] for a, b in zip(e[:-1], e[1:])] + [e[-1:]])
def ground():
    """Vertices (N, 3) in the local frame and upward triangles (M, 3)."""
    out = LAWN + RIM; fx = [v for f in FLOORS for v in f[:2]]; fy = [v for f in FLOORS for v in f[2:4]]
    xs = _lines([-out, out, -LAWN, LAWN] + [v + d for v in fx if abs(v) < LAWN - .3 for d in (-RAMP, 0, RAMP)])
    ys = _lines([-out, out, -LAWN, LAWN] + [v + d for v in fy for d in (-RAMP, 0, RAMP)])
    X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = .015 - .165 * np.clip((np.maximum(abs(X), abs(Y)) - LAWN) / RIM, 0, 1)
    inside = np.maximum(abs(X), abs(Y)) <= LAWN + 1e-6
    for x0, x1, y0, y1, h in FLOORS:            # full height inside, down to the lawn over RAMP outside
        d = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)); Z = np.where(inside, np.maximum(Z, .015 + (h - .015) * np.clip(1 - d / RAMP, 0, 1)), Z)
    n, m = X.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
    return np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.c_[i, i + m, i + m + 1], np.c_[i, i + m + 1, i + 1]])
