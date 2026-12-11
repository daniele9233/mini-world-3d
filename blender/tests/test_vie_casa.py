# -*- coding: utf-8 -*-
"""Le vie di casa a Corralejo come nella mappa di Daniele dell'11/12/2026 (riferimenti/luoghi/corralejo/vie_casa/):
il giro giallo C. Anzuelo dalla rotonda, C. Juan Sebastián Elcano, C. Palangre, C. Geraneo; il parcheggio con le auto
davanti a casa (blu), il palazzo in costruzione su Palangre (viola), la vietta di casa lunga con più palazzi (rossa).
Coordinate locali di Corralejo in metri (x est, y nord). Nessun numero civico."""
import os
import numpy as np
import pytest

OLW = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'olw')
ANZUELO = (-60.0, -22.8, 4.95, 9.35)      # asfalto (x0, x1, y0, y1), in P7; da x -22.8 alla rotonda e' della P6
GERANEO = (-50.5, -46.5, 9.35, 31.65)
PALANGRE = (-59.7, -24.9, 31.65, 35.25)
ELCANO = (-24.9, -21.3, 9.35, 35.25)
PARCHEGGIO = (-60.0, -50.85, 10.95, 30.35)
VIETTA = (-45.0, -31.8, 20.45, 23.15)     # dal marciapiede di Geraneo al palazzo che la chiude
CANTIERE = (-55.0, -34.2, 36.6, 46.2)


def facce(sk):
    V, F, UV, M, Tn = sk.g.arrays(); M = np.asarray(M)
    idx = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); P = V[idx]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return dict(M=M, cen=P.mean(1), nrm=n)


def dentro(c, x0, x1, y0, y1):
    return (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)


def scatole(sk, pref='hull_'):
    """(nome, minimo, massimo) dei collider a scatola."""
    out = []
    for c in sk.col:
        if c.get('kind') == 'hull' and c['name'].startswith(pref):
            q = np.asarray(c['pts'], float).reshape(-1, 3); out.append((c['name'], q.min(0), q.max(0)))
    return out


def asfalto_in(f, x, y, r=.45):
    m = (f['M'] == 'ASPHALT') & (f['nrm'][:, 2] > .9) & (np.hypot(f['cen'][:, 0] - x, f['cen'][:, 1] - y) < r)
    return int(m.sum())


@pytest.fixture(scope='module')
def p7():
    from olw import casa_p7
    return casa_p7.build()


@pytest.fixture(scope='module')
def f7(p7):
    return facce(p7)


# ---------------------------------------------------------------- la P6: Anzuelo parte dalla rotonda, Elcano dietro l'avenida
def test_anzuelo_arriva_alla_rotonda(geo):
    road = dentro(geo['cen'], -21.6, -12.6, 5.5, 8.8) & (geo['nrm'][:, 2] > .9)
    assert (road & (geo['M'] == 'ASPHALT')).sum() > 60
    assert (road & (geo['M'] == 'SLABS')).sum() == 0


def test_niente_rosa_su_elcano(geo):
    assert (dentro(geo['cen'], -21.9, -20.2, 11.0, 38.0) & (geo['M'] == 'SLABS')).sum() == 0


def test_palazzi_avenida_lasciano_posto_a_elcano(p6):
    b = {n: (lo, hi) for n, lo, hi in scatole(p6, 'hull_stone_p6_w')}
    for n in ('hull_stone_p6_w1_angolo', 'hull_stone_p6_w2_edelweiss', 'hull_stone_p6_w3_balconi'):
        assert abs(b[n][0][0] + 20.16) < .06, n
        assert abs(b[n][1][0] + 13.0) < .06, n        # la facciata sull'avenida non si muove


def test_retro_su_elcano_con_porte(p6):
    d = [np.asarray(a['m'])[:3, 3] for a in p6.anchors if a['kind'] == 'door']
    d = np.array([p for p in d if -20.8 < p[0] < -20.3])
    for y0, y1 in ((10.8, 17.4), (17.6, 27.4), (27.6, 38.35)):
        assert ((d[:, 1] > y0) & (d[:, 1] < y1)).sum() >= 1, (y0, y1)


# ---------------------------------------------------------------- la P7: il giro giallo
@pytest.mark.parametrize('x, y', [(-35.0, 7.2), (-56.0, 7.2), (-24.0, 7.2), (-48.5, 15.0), (-48.5, 27.0),
                                  (-40.0, 33.4), (-29.0, 33.4), (-23.1, 15.0), (-23.1, 30.0)])
def test_giro_giallo_asfaltato(f7, x, y):
    assert asfalto_in(f7, x, y) > 0


def test_strade_libere(p7):
    for name, lo, hi in scatole(p7):
        if 'paletto' in name: continue
        for x0, x1, y0, y1 in (ANZUELO, GERANEO, PALANGRE, ELCANO):
            assert not (hi[0] > x0 + .3 and lo[0] < x1 - .3 and hi[1] > y0 + .3 and lo[1] < y1 - .3), name


# ---------------------------------------------------------------- il parcheggio con le auto davanti a casa
def test_parcheggio_con_auto(p7):
    auto = [(lo + hi) / 2 for n, lo, hi in scatole(p7) if '_auto_' in n]
    c = np.array(auto).reshape(-1, 3)
    assert dentro(c, *PARCHEGGIO).sum() >= 9


def test_parcheggio_di_fronte_casa(p7):
    b = {n: (lo, hi) for n, lo, hi in scatole(p7)}
    lo, hi = b['hull_stone_p7_casa']
    assert lo[0] > GERANEO[1] - .1 and lo[0] - GERANEO[1] < 1.7       # casa sul lato est di Geraneo
    assert PARCHEGGIO[1] < GERANEO[0] and PARCHEGGIO[2] < (VIETTA[2] + VIETTA[3]) / 2 < PARCHEGGIO[3]


# ---------------------------------------------------------------- il palazzo in costruzione su Palangre
def test_cantiere_su_palangre(p7):
    s = [(n, lo, hi) for n, lo, hi in scatole(p7) if '_cantiere' in n]
    c = np.array([(lo + hi) / 2 for _, lo, hi in s]).reshape(-1, 3)
    assert dentro(c, *CANTIERE).sum() >= 2
    assert max(hi[2] for n, lo, hi in s) > 14.0                        # la gru si vede da lontano


# ---------------------------------------------------------------- la vietta di casa: lunga, con piu' palazzi
def test_vietta_libera_e_lunga(p7):
    x0, x1, y0, y1 = VIETTA
    assert x1 - x0 >= 12.5
    for name, lo, hi in scatole(p7, 'hull_stone_'):
        if hi[2] - lo[2] < 1.2: continue
        assert not (hi[0] > x0 + .2 and lo[0] < x1 - .2 and hi[1] > y0 + .2 and lo[1] < y1 - .2), name


def test_vietta_con_piu_palazzi(p7):
    x0, x1, y0, y1 = VIETTA
    case = [(n, lo, hi) for n, lo, hi in scatole(p7, 'hull_stone_p7_') if hi[2] - lo[2] > 5.0 and (hi[0] - lo[0]) * (hi[1] - lo[1]) > 12]
    over = lambda lo, hi: min(hi[0], x1) - max(lo[0], x0) > 1.0
    nord = {n for n, lo, hi in case if over(lo, hi) and y1 - .3 < lo[1] < y1 + 2.0}
    sud = {n for n, lo, hi in case if over(lo, hi) and y0 - 1.0 < hi[1] < y0 + .3}
    fondo = {n for n, lo, hi in case if abs(lo[0] - x1) < .5 and lo[1] < (y0 + y1) / 2 < hi[1]}
    assert len(nord) >= 2 and len(sud) >= 2 and len(fondo) == 1, (nord, sud, fondo)


def test_elcano_tra_due_file_di_case(p7):
    est = [hi[0] for n, lo, hi in scatole(p7, 'hull_stone_p7_') if hi[2] - lo[2] > 5.0 and abs(hi[0] - (ELCANO[0] - 1.4)) < .25]
    assert len(est) >= 3                                               # le case dell'isolato guardano Elcano


def test_nessun_numero_civico():
    src = open(os.path.join(OLW, 'geranio_p7.py'), encoding='utf-8').read() + open(os.path.join(OLW, 'casa_p7.py'), encoding='utf-8').read()
    for s in ('N 2', 'N2', '_n2(', '_plaque_n', 'casa_n2'):
        assert s not in src, s
