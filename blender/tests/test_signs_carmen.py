# -*- coding: utf-8 -*-
"""Test dell'atlante insegne signs_carmen (Task 1 del piano docs/CORRALEJO_ESEMPIO_PIANO.md)."""
import os
import numpy as np
from aiuti import *

NOMI = {'makhoul', 'mantra', 'mantra_lotus', 'gorilla_badge', 'gorilla_info', 'bossa_plank', 'bossa_menu', 'bossa_flag',
        'alehop', 'alehop_blade', 'alehop_cow', 'supermarket', 'hiperdino', 'fresh_cut', 'snacks_corner',
        'ofertas_stand', 'hoplaco_board', 'anno2011'}


def test_atlante_ha_tutte_le_insegne():
    from olw import signs_carmen
    assert NOMI <= set(signs_carmen.build())


def test_rettangoli_dentro_e_separati():
    from olw import signs_carmen
    R = [(n, r) for n, (_, r) in signs_carmen.SIGNS.items()]
    for n, (x, y, w, h) in R:
        assert x >= 0 and y >= 0 and x + w <= signs_carmen.W and y + h <= signs_carmen.H, n
    for i in range(len(R)):
        for j in range(i + 1, len(R)):
            (a, (x0, y0, w0, h0)), (b, (x1, y1, w1, h1)) = R[i], R[j]
            assert x0 + w0 <= x1 or x1 + w1 <= x0 or y0 + h0 <= y1 or y1 + h1 <= y0, (a, b)


def test_ogni_insegna_ha_scritte():
    from PIL import Image
    from olw import signs_carmen
    signs_carmen.build()
    im = np.asarray(Image.open(os.path.join(ROOT, 'assets', 'textures', 'web', 'signs_carmen_c.png')).convert('L'), np.float32)
    for n, (_, (x, y, w, h)) in signs_carmen.SIGNS.items():
        assert im[y:y + h, x:x + w].std() > 18, n


def test_materiale_registrato():
    assert materials()['SIGN_CARMEN'] == {'fam': 'sign', 'tex': 'signs_carmen_c.png', 'rough': 0.55, 'm': 'none'}


def test_texture_pronta_per_il_gioco():
    assert os.path.exists(os.path.join(ROOT, 'public', 'textures', 'signs_carmen_c.ktx2'))


def test_pannello_usa_il_materiale_scelto():
    from olw.carmen_p6 import _sign_panel_xy
    assert set(_sign_panel_xy([0, 0, 1, 1], 0, 0, 0, 1, 1, face='+y', mat='SIGN_CARMEN').arrays()[3]) == {'SIGN_CARMEN'}
