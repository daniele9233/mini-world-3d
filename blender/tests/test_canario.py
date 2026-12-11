# -*- coding: utf-8 -*-
"""Corralejo come nel video (11/12/2026): case di calce bianca pulita con infissi blu e verdi, senza pietra, cantonali,
intonaco scrostato o persiane all'italiana; tapparelle sui palazzi nuovi. Le regole predefinite di town.py restano
quelle della piazza. Si lanciano da our-little-world:  python -m pytest blender/tests -q"""
import numpy as np
import pytest
from olw import town as TN, nord_p8 as NP8, props_canarie as PC, arch as A
from olw.canario import ROLLO_T

FAC = {0: [dict(t='win', x=1.3, w=1.0, h=1.2, z=1.1), dict(t='door', x=3.2, w=1.0, h=2.2), dict(t='door', x=4.9, w=1.0, h=2.3, arch=1),
           dict(t='win', x=1.3, w=1.0, h=1.2, z=4.3), dict(t='bal', x=3.6, w=.9, h=2.1, z=3.4), dict(t='shop', x=8.0, w=3.2, h=2.6, name='prova')],
       1: [dict(t='win', x=2.5, w=1.0, h=1.2, z=4.3)], 2: [], 3: []}
NO = {'STONE', 'PLASTER'}       # pietra (travertino) e intonaco con la maschera dello scrostato


def facce(g):
    V, F, UV, M, Tn = g.arrays()
    return np.asarray(M), V[np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]])].mean(1)


def fuori(cen, x0, y0, x1, y1, d=.45):
    """Facce che non stanno dentro la casa (oltre i vani di porte e finestre): l'arredo dei negozi non conta."""
    return ~((cen[:, 0] > x0 + d) & (cen[:, 0] < x1 - d) & (cen[:, 1] > y0 + d) & (cen[:, 1] < y1 - d))


def materiali(st, quoins=()):
    sk = TN.Sink()
    TN.building(sk, 'hull_stone_prova', [(0, 0), (10, 0), (10, 5), (0, 5)], 6.75, dict(st, strings=(3.3,)), FAC, np.random.default_rng(5),
                roof=NP8.ROOF, bead=(0, 1, 2, 3), quoins=quoins)
    M, cen = facce(sk.g)
    return set(M[fuori(cen, 0, 0, 10, 5)].tolist())


def test_casa_canaria_senza_pietra_ne_intonaco():
    for st in (NP8.stile(NP8.WH, PC.BLUE, PC.BLUE_D), NP8.stile(NP8.CREAM, NP8.BROWN, NP8.BROWN, render=True, zocalo='lava')):
        assert not materiali(st) & NO


def test_tapparelle_solo_sui_palazzi_nuovi():
    assert 'PAINTMETAL' in materiali(NP8.stile(NP8.WH, PC.BLUE, PC.BLUE_D, rollo=True))
    assert 'PAINTMETAL' not in materiali(NP8.stile(NP8.WH, PC.BLUE, PC.BLUE_D))


def test_regole_della_piazza_invariate():
    """Senza le chiavi di canario() la casa resta quella della piazza: cornici e cantonali di pietra, intonaco vecchio."""
    m = materiali({}, quoins=(0, 1))
    assert NO <= m and 'PAINTMETAL' not in m


@pytest.fixture(scope='module')
def p8():
    return NP8.build()


def test_p8_case_pulite(p8):
    M, cen = facce(p8.g); n = 0
    for c in p8.col:
        if c['kind'] != 'hull' or c['name'] not in p8.fac: continue                 # solo le case (town.building)
        p = np.asarray(c['pts']); (a0, b0), (a1, b1) = p[:, :2].min(0), p[:, :2].max(0); n += 1
        sel = (cen[:, 0] > a0 - .9) & (cen[:, 0] < a1 + .9) & (cen[:, 1] > b0 - .9) & (cen[:, 1] < b1 + .9) & (cen[:, 2] > .7) & fuori(cen, a0, b0, a1, b1)
        assert sel.sum() > 500 and not set(M[sel].tolist()) & NO, c['name']
    assert n >= 9


@pytest.mark.parametrize('drop', [.06, .5, 1.1])
def test_tapparella_senza_compenetrazioni(drop):
    """La luce si cuoce sui vertici con Cycles: un vertice chiuso dentro un altro pezzo resta nero (stecche nere in ombra
    e di notte). Le stecche e la barra non entrano nelle guide; le guide non toccano i lati, il davanzale e l'architrave."""
    w, h = 1.0, 1.25
    V, F = A.roller_blind(w, h, ROLLO_T, np.random.default_rng(3), drop=drop).arrays()[:2]
    Fq = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); P = V[Fq]; lo, hi = P.min(1), P.max(1)
    assert np.abs(V[:, 0]).max() <= w / 2 - .001 and V[:, 2].min() >= .002 and V[:, 2].max() <= h - .002
    for s in (-1, 1):                                  # guida: le facce alte e strette lungo un lato
        gd = (hi[:, 2] - lo[:, 2] > .8 * h) & (s * lo[:, 0] > w / 2 - .06) & (s * hi[:, 0] > w / 2 - .06)
        assert gd.sum() >= 4
        g0, g1 = lo[gd].min(0) + .0005, hi[gd].max(0) - .0005
        dentro = np.all((V > g0) & (V < g1), 1); dentro[np.unique(Fq[gd])] = False
        assert not dentro.any(), f'{dentro.sum()} vertici dentro la guida {s:+d}'

