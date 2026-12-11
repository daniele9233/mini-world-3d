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
VIETTA = (-45.0, -29.6, 20.45, 23.15)     # dal marciapiede di Geraneo al palazzo che la chiude
CORTILE = (-37.1, -32.1, 15.6, 20.35)     # il parcheggio della vietta, a destra (linea blu della mappa dell'11/12 sera)
PORTONI = {'primo': -39.5, 'casa': -30.6}  # portoni con 3 gradini: il primo palazzo (linea verde), il loro (linea gialla)
INSEGNE_ANZUELO = ('jewellers', 'calle_anzuelo', 'menara', 'sucre', 'santa_ana', 'komodo', 'citrus', 'pizzeria', 'la_mamma')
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
    lo, hi = b['hull_stone_p7_primo']
    assert lo[0] > GERANEO[1] - .1 and lo[0] - GERANEO[1] < 1.7       # la vietta di casa parte dal lato est di Geraneo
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


# ---------------------------------------------------------------- 11/12 sera: la vietta con i portoni, il parcheggio, casa in fondo
def test_casa_in_fondo_alla_vietta(p7):
    b = {n: (lo, hi) for n, lo, hi in scatole(p7)}
    lo, hi = b['hull_stone_p7_casa']
    assert abs(hi[1] - VIETTA[2]) < .4 and lo[0] < VIETTA[1] - 1.5 and hi[0] > VIETTA[1]     # a destra, in fondo alla vietta
    lo, hi = b['hull_stone_p7_primo']
    assert abs(hi[1] - VIETTA[2]) < .4 and lo[0] < VIETTA[0] < hi[0]                         # il primo palazzo, all'ingresso


def test_portoni_con_tre_gradini(p7):
    for k, x in PORTONI.items():
        g = sorted([(lo, hi) for n, lo, hi in scatole(p7, 'col_') if f'_gradino_{k}_' in n], key=lambda b: b[1][2])
        assert len(g) == 3, k
        assert all(abs((lo[0] + hi[0]) / 2 - x) < .35 for lo, hi in g), k
        top = [hi[2] for lo, hi in g]
        assert .10 < top[0] < top[1] < top[2] < .62, (k, top)
        fuori = [hi[1] for lo, hi in g]                                # piu' alto il gradino, piu' vicino al muro a sud
        assert fuori[0] > fuori[1] > fuori[2] > VIETTA[2] - .2, (k, fuori)
        assert fuori[0] < VIETTA[3] - 1.2, (k, fuori)                  # la vietta resta percorribile


def test_parcheggio_della_vietta_con_auto(p7):
    auto = np.array([(lo + hi) / 2 for n, lo, hi in scatole(p7) if '_auto_' in n]).reshape(-1, 3)
    assert 2 <= dentro(auto, *CORTILE).sum() <= 3
    for name, lo, hi in scatole(p7, 'hull_stone_'):
        if hi[2] - lo[2] < 1.2: continue
        assert not (hi[0] > CORTILE[0] + .2 and lo[0] < CORTILE[1] - .2 and hi[1] > CORTILE[2] + .2 and lo[1] < CORTILE[3] - .2), name


# ---------------------------------------------------------------- 11/12 sera: C. Anzuelo con i negozi delle foto
def insegne(sk, rect):
    """Centri delle facce SIGN_CARMEN del Sink che mostrano il rettangolo `rect` dell'atlante."""
    V, F, UV, M, Tn = sk.g.arrays(); M = np.asarray(M); uvc = np.asarray(UV).mean(1)
    idx = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); u0, v0, u1, v1 = rect
    m = (M == 'SIGN_CARMEN') & (uvc[:, 0] > u0) & (uvc[:, 0] < u1) & (uvc[:, 1] > v0) & (uvc[:, 1] < v1)
    return V[idx[m]].mean(1).reshape(-1, 3)


def test_anzuelo_con_i_negozi_delle_foto(p6, p7):
    from olw import signs_carmen as SC
    R = SC.rects()
    for k in INSEGNE_ANZUELO:
        c = np.vstack([insegne(p6, R[k]), insegne(p7, R[k])])
        assert dentro(c, -50.0, -10.0, -1.0, 17.5).sum() >= 1, k


def test_menara_con_la_torre_dell_orologio(p7):
    b = {n: (lo, hi) for n, lo, hi in scatole(p7)}
    lo, hi = b['hull_stone_p7_menara_torre']
    assert hi[2] > 12.5 and ELCANO[0] - 7.0 < lo[0] < ELCANO[0] and lo[1] < 14.0


# ---------------------------------------------------------------- 12/12: la via al mare aperta tra Ale-Hop e il supermercato (foto 24, 34)
def test_via_al_mare_aperta_tra_ale_hop_e_supermercato(p6):
    b = {n: (lo, hi) for n, lo, hi in scatole(p6)}
    lo, hi = b['hull_stone_p6_supermercato']
    assert lo[0] < 2.0 and lo[1] > 28.3 and hi[1] > 32.0 and hi[2] > 5.0      # all'angolo nord della via, sull'avenida
    assert b['hull_stone_p6_galleria_est'][1][1] < 21.6                       # Ale-Hop si ferma a sud della via
    via = [np.asarray(c['pts'], float).reshape(-1, 3) for c in p6.col if 'via_mare' in c['name'] and c.get('kind') != 'hull']
    assert via and min(v[:, 0].min() for v in via) < 2.0                      # la via parte dall'avenida
    for n, lo_, hi_ in scatole(p6):                                           # e nella sua bocca non c'e' niente di alto
        if lo_[0] < 9.8 and hi_[0] > 2.3 and lo_[1] < 28.0 and hi_[1] > 22.0 and 'nocam' not in n:
            assert hi_[2] - lo_[2] < 1.6, n


def _quadri(sk, nome):
    from olw import signs_carmen as SC
    V, F, UV, M, Tn = sk.g.arrays(); M = np.asarray(M); uvc = np.asarray(UV).mean(1)
    idx = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); u0, v0, u1, v1 = SC.rects()[nome]
    m = (M == 'SIGN_CARMEN') & (uvc[:, 0] > u0) & (uvc[:, 0] < u1) & (uvc[:, 1] > v0) & (uvc[:, 1] < v1)
    return V[idx[m]]


def test_logo_e_scritta_del_supermercato(p6):
    """Foto 24: sulla facciata della via al mare il logo HiperDino grande e SUPERMARKET; sull'avenida SUPERMARKET e il logo."""
    via = lambda P: [p for p in P if p[:, 1].max() < 28.6 and 1.5 < p[:, 0].min() and p[:, 0].max() < 9.9]
    avenida = lambda P: [p for p in P if p[:, 0].max() < 1.75 and p[:, 1].min() > 28.3]
    logo, scritta = _quadri(p6, 'hiperdino_logo'), _quadri(p6, 'supermarket')
    assert via(logo) and min(np.ptp(p[:, 0]) for p in via(logo)) >= 2.0
    assert via(scritta) and max(np.ptp(p[:, 0]) for p in via(scritta)) >= 3.0
    assert avenida(logo) and avenida(scritta) and max(np.ptp(p[:, 1]) for p in avenida(scritta)) >= 2.0


# ---------------------------------------------------------------- 12/12: il parchetto con le palme al posto del muro (foto 12, 37-40)
PARCO = (-59.9, -41.3, -5.6, 3.9)        # tra il marciapiede sud di C. Anzuelo e il muro bianco con la grata


def test_parchetto_con_le_palme_al_posto_del_muro(p7):
    b = {n: (lo, hi) for n, lo, hi in scatole(p7)}
    lo, hi = b['hull_stone_p7_muro_anzuelo_celosia']
    assert hi[1] < PARCO[2] + .5 and lo[0] < -58.0 and hi[0] > -42.0       # il muro sta in fondo al parchetto, non sul marciapiede
    palme = [(lo + hi) / 2 for n, (lo, hi) in b.items() if 'palma_parco' in n]
    assert len(palme) >= 5
    for c in palme:
        assert PARCO[0] < c[0] < PARCO[1] and PARCO[2] < c[1] < PARCO[3]


def test_parco_giochi_con_lo_steccato(p7):
    assert len([n for n, lo, hi in scatole(p7) if 'giochi' in n]) >= 3    # altalena, scivolo, panchine
    f = facce(p7)
    steccato = dentro(f['cen'], PARCO[0], PARCO[1], PARCO[2], PARCO[3]) & (f['M'] == 'WOODPAINT')
    assert steccato.sum() >= 200                                              # lo steccato a colori


def test_marciapiede_largo_davanti_al_parchetto(p7):
    """Da C. Anzuelo si cammina fino ai sassi del parchetto: il marciapiede e' largo un metro (prima 26 cm sotto il muro).
    Oltre y 3.95 finisce il piano del paese e il terreno sale fino a mezzo metro: li' comincia l'aiuola rialzata."""
    cols = [(lo, hi) for n, lo, hi in scatole(p7, 'col_')]
    for x in (-56.0, -50.0, -44.0):
        for y in (4.05, 4.6):
            assert any(lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and hi[2] < .3 for lo, hi in cols), (x, y)


@pytest.fixture(scope='module')
def p2():
    from olw import dune_p2
    return dune_p2.build()


def test_la_sabbia_delle_dune_si_ferma_al_muro_del_parchetto(p2):
    """12/12: il foglio di sabbia delle dune (P2) arrivava fino a y 1.15, alto fino a 1.2 m, anche dove ora c'e' il parchetto
    (prima era nascosto dal muro sul marciapiede): dentro il parchetto resta sotto il pavimento dei giochi (0.55)."""
    f = facce(p2)
    m = (f['M'] == 'DUNESAND') & dentro(f['cen'], PARCO[0], PARCO[1], -5.45, PARCO[3])
    assert not m.any() or f['cen'][m, 2].max() < .54
    for c in p2.col:
        if c['name'] == 'col_sand_p2_dune':
            P = np.asarray(c['pts'], float).reshape(-1, 3)
            v = dentro(P, PARCO[0], PARCO[1], -5.45, PARCO[3])
            assert not v.any() or P[v, 2].max() < .54
