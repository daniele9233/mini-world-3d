# -*- coding: utf-8 -*-
"""Budgets of every builder (runs with plain Python or Blender): static tris, instance counts, total tris, build time,
then a sample piazza (what the lead is likely to place) with totals and build time.
python blender/scripts/test_plants_budget.py"""
import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import plants as pl

OBS = [(1.0, 1.9, 1.0, 2.3), (3.4, 4.5, 0.0, 2.35), (1.0, 1.9, 3.5, 4.9), (3.5, 4.4, 3.5, 4.9)]
B = [('lemon_tree', lambda d: pl.lemon_tree(1, density=d)), ('olive_tree', lambda d: pl.olive_tree(1, density=d)), ('cypress', lambda d: pl.cypress(1, density=d)),
     ('stone_pine', lambda d: pl.stone_pine(1, density=d)), ('oleander', lambda d: pl.oleander(1, density=d)), ('boxwood ball', lambda d: pl.boxwood(1, density=d)),
     ('boxwood cone', lambda d: pl.boxwood(1, .3, 'cone', density=d)), ('hydrangea', lambda d: pl.hydrangea(1, density=d)), ('lavender', lambda d: pl.lavender(1, density=d)),
     ('rosemary', lambda d: pl.rosemary(1, density=d)), ('fern', lambda d: pl.fern(1, density=d)), ('agave', lambda d: pl.agave_or_aloe(1, density=d)), ('aloe', lambda d: pl.agave_or_aloe(1, 'aloe', .3, density=d)),
     ('geranium', lambda d: pl.geranium(1, density=d)), ('geranium cascade', lambda d: pl.geranium(1, cascade=True, density=d)), ('geranium_box 1m', lambda d: pl.geranium_box(1., 1, density=d)),
     ('petunia_box 1m', lambda d: pl.petunia_box(1., 1, density=d)), ('hanging_wisteria 1.5m', lambda d: pl.hanging_wisteria(1.5, 1, density=d)), ('potted_mix', lambda d: pl.potted_mix(1, density=d)),
     ('pergola_vine 4x3', lambda d: pl.pergola_vine(4, 3, 2.5, 1, density=d))] + [(f'climber {k} 6x6 c.30', (lambda k: lambda d: pl.climber(6, 6, 1, k, OBS, [.5, 2.6], .30, density=d))(k)) for k in pl.CLIMBER_KINDS]
if __name__ == '__main__':
    print(f"{'builder':28s} {'dens':>4s} {'static':>7s} {'inst':>6s} {'total tris':>10s} {'time':>6s}  instances"); T0 = time.time()
    for name, f in B:
        for d in (1., .5):
            t = time.time(); p = f(d); t = time.time() - t; print(f'{name:28s} {d:4.1f} {p.static.tris():7d} {p.ninst():6d} {p.tris():10d} {t:6.2f}  {p.counts() if d == 1 else ""}')
    print('all builders x2:', round(time.time() - T0, 1), 's')
    # sample piazza: hero near the fountain, far elsewhere
    t = time.time(); P = pl.Plant(); rng = np.random.default_rng(0)
    for i in range(6): P.merge(pl.lemon_tree(i + 1, density=1. if i < 3 else .6))
    for i in range(2): P.merge(pl.olive_tree(i + 1, density=.8))
    for i in range(3): P.merge(pl.cypress(i + 1, rng.uniform(8, 10), density=.5))
    P.merge(pl.stone_pine(1, density=.5))
    for i in range(4): P.merge(pl.oleander(i + 1, density=.6))
    for i in range(6): P.merge(pl.boxwood(i + 1, density=.6))
    for i in range(4): P.merge(pl.hydrangea(i + 1, density=.7)); P.merge(pl.lavender(i + 1, density=.7))
    for i in range(6): P.merge(pl.potted_mix(i, density=.8)); P.merge(pl.geranium(i + 1, density=.8, cascade=i % 2 == 0))
    for i in range(3): P.merge(pl.rosemary(i + 1, density=.7)); P.merge(pl.agave_or_aloe(i + 1, ('agave', 'aloe')[i % 2], density=.8)); P.merge(pl.fern(i + 1, density=.8))
    for i in range(14): P.merge(pl.geranium_box(.9, i + 1, density=.5))
    for i in range(8): P.merge(pl.petunia_box(.9, i + 1, density=.5))
    for i in range(6): P.merge(pl.hanging_wisteria(1.6, i + 1, density=.6))
    for i, k in enumerate(('ivy', 'wisteria', 'bougainvillea', 'jasmine', 'vine', 'rose')): P.merge(pl.climber(5, 7, i + 1, k, OBS, [.5], .26, density=1. if i < 2 else .5))
    P.merge(pl.pergola_vine(4, 3, 2.6, 1, density=.8))
    pts = np.c_[rng.uniform(-18, 18, 2600), rng.uniform(-18, 18, 2600), np.zeros(2600)]; P.merge(pl.ground_scatter(pts, 1))
    print(f'SAMPLE PIAZZA: build {time.time() - t:.1f}s | instances {P.ninst()} | static tris {P.static.tris()} | total tris {P.tris()} | templates {len(P.inst)}')
