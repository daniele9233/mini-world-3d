# -*- coding: utf-8 -*-
"""Costanti e funzioni comuni dei test dell'esempio Corralejo (piano docs/CORRALEJO_ESEMPIO_PIANO.md).
Coordinate locali di Corralejo in metri (x est, y nord, z su), come in olw/carmen_p6.py."""
import os, json
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MAT = os.path.join(ROOT, 'blender', 'materials', 'materials.json')
# Zone dell'esempio (x0, x1, y0, y1). Si restringono solo per escludere un edificio che non ne fa parte, annotandolo qui.
ZONE = {'arcata': (1.5, 10.7, 10.4, 21.45), 'casa_5b': (10.5, 16.4, 10.4, 21.4),
        'via_mare': (1.5, 29.9, 20.3, 32.4), 'ovest_W1_W3': (-22.4, -12.8, 10.7, 38.5)}
# Passaggio che deve restare libero per Gioia dalla via al mare alla spiaggia: dal 11/12 la via parte di nuovo dall'avenida,
# tra Ale-Hop e il supermercato (foto 24 e 34 di Daniele: «fra ale hop e il supermarket c'è la via che porta al mare»).
CORRIDOIO = (2.3, 29.5, 23.7, 26.6)


def in_box(c, x0, x1, y0, y1):
    return (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)


def sign_faces(geo, rect, mat='SIGN_CARMEN'):
    """Facce di materiale `mat` il cui centro UV cade nel rettangolo `rect` = [u0, v0, u1, v1] dell'atlante."""
    u0, v0, u1, v1 = rect; c = geo['uvc']
    return (geo['M'] == mat) & (c[:, 0] > u0) & (c[:, 0] < u1) & (c[:, 1] > v0) & (c[:, 1] < v1)


def inst_pos(p6, key):
    """Posizioni (n, 3) delle istanze `key` del Sink (matrici 4x4)."""
    return np.asarray(p6.inst[key].m)[:, :3, 3] if key in p6.inst else np.zeros((0, 3))


def string_lights(p6):
    """Posizioni (n, 3) delle lampadine delle file di lucine appese."""
    s = [l['pos'] for l in p6.lights if l.get('kind') == 'string']
    return np.array(s, float).reshape(-1, 3)


def materials():
    return json.load(open(MAT, encoding='utf-8'))
