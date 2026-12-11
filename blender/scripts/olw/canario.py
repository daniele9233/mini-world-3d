# -*- coding: utf-8 -*-
"""Corralejo's houses as in the walking-tour video (11/12/2026): clean lime-white render, blue and green joinery, painted
window surrounds and floor bands, no stone dressings, quoins or Italian louvred shutters; Spanish roller blinds on the
newer blocks; a basalt or painted plinth. canario(style) turns any town.building style into this look and keeps its
colours (wall, accent, frames). The town.py defaults stay those of the piazza: only Corralejo passes these keys."""
from .core import hexc

LAVA_T = hexc('#5f5954', .10)     # basalt cladding (piedra volcanica): plinths and door steps
ROLLO_T = hexc('#ece8df', .04)    # off-white aluminium roller blinds
GRIGIO = hexc('#8f8b85', .10)     # warm grey that tones down painted plinths


def mix(a, b, k, alpha=None):
    c = tuple(a[i] * (1 - k) + b[i] * k for i in range(3))
    return c + ((a[3] if len(a) > 3 else 0.0) if alpha is None else alpha,)


def canario(st, recercado=None, zocalo='pinta', rollo=False, ringhiera=None, vecchia=False):
    """recercado: colour of the painted window surrounds (default: the wall, a touch whiter); zocalo: 'lava' (basalt
    cladding), 'pinta' (band in the accent colour, toned down) or None; rollo: roller blinds instead of shutters;
    ringhiera: balcony rail colour (default: the window frames); vecchia: hand-trowelled lime instead of smooth render."""
    s = dict(st); wall = s.get('plaster', hexc('#f1ebdf')); soft = mix(wall, hexc('#f8f6f1'), .40, .04)
    s.update(wallmat='WHITEWASH' if vecchia else 'RENDER', damage=0.0, streak=.12,
             sur='plaster', sur_mat='RENDER', sill_mat='RENDER', band=recercado or soft, door_sur='plaster', shop_sur='plaster',
             arch_mat='RENDER', vous=False, string_mat='RENDER', string_t=soft, shop_mat='RENDER',
             slab_mat='RENDER', bal_t=soft, corbels=0, rail='plain', rail_t=ringhiera or s.get('frame'),
             louvers=False, sh='rollo' if rollo else None, rollo_t=ROLLO_T, step_mat='LAVA', step_t=LAVA_T, roommat='RENDER')
    if zocalo == 'lava': s.update(plinth=.66, plinth_mat='LAVA', plinth_t=LAVA_T, plinth_grime=.45)
    elif zocalo == 'pinta': s.update(plinth=.50, plinth_mat='RENDER', plinth_t=mix(s.get('shutter', GRIGIO), GRIGIO, .45, .10), plinth_grime=.12)
    else: s['plinth'] = 0
    return s
