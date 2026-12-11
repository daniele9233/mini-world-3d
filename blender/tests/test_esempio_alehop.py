# -*- coding: utf-8 -*-
"""Test dell'esempio «angolo Ale-Hop, via al mare, Bossa Beach» (piano docs/CORRALEJO_ESEMPIO_PIANO.md).
Si lanciano da our-little-world:  python -m pytest blender/tests -q"""
import json
import numpy as np
import pytest
from aiuti import *
from olw import signs_carmen


# ---------------------------------------------------------------- Task 0: guardie che restano verdi per tutto il lavoro
def test_corridoio_libero(p6):
    x0, x1, y0, y1 = CORRIDOIO
    for c in p6.col:
        p = np.asarray(c['pts'])
        if c['kind'] == 'hull':
            assert not (p[:, 0].max() > x0 and p[:, 0].min() < x1 and p[:, 1].max() > y0 and p[:, 1].min() < y1), c['name']


def test_budget_facce(geo):
    assert len(geo['M']) <= 364_000


# ---------------------------------------------------------------- Task 2: muri bianchi puliti, niente fioriere
@pytest.mark.parametrize('zona', ['arcata', 'casa_5b', 'via_mare', 'ovest_W1_W3'])
def test_niente_intonaco_rovinato(geo, zona):
    assert (in_box(geo['cen'], *ZONE[zona]) & (geo['M'] == 'PLASTER')).sum() == 0


def test_materiale_render():
    assert json.load(open(MAT, encoding='utf-8'))['RENDER'] == {'fam': 'std', 'set': 'whitewash', 'uv': 0.42, 'rough': 0.86, 'n': 0.35, 'neutral': 1, 'm': 'dirt'}


@pytest.mark.parametrize('zona', ['arcata', 'casa_5b', 'via_mare'])
def test_niente_fioriere_alle_finestre(p6, zona):
    for k in ('leaf_geranium', 'petal_geranium', 'petal_geranium_s'):
        t = inst_pos(p6, k)
        assert (in_box(t, *ZONE[zona]) & (t[:, 2] > 1.2)).sum() == 0, k


# ---------------------------------------------------------------- Task 3: angolo Ale-Hop
def test_mucca_come_nel_video():
    from olw import props_canarie as PC
    V, F, UV, M, Tn = PC.alehop_cow(seed=66, decal_rect=signs_carmen.rects()['alehop_cow']).arrays(); M = np.asarray(M)
    assert 2.05 <= np.ptp(V[:, 0]) <= 2.35 and 1.55 <= V[:, 2].max() <= 1.80        # lunga e alta come una vera
    assert (M == 'BRASS').sum() > 0 and (M == 'SIGN_CARMEN').sum() == 2             # campanaccio, scritta sui due fianchi
    assert (np.abs(Tn[:, :3] - np.array([0xb8, 0x62, 0x2a]) / 255).max(1) < .06).sum() > 50   # collare arancione
    assert 'STONE' not in set(M)                                                    # niente piedistallo


def test_vaso_bianco_con_ulivo(geo):
    d = np.hypot(geo['cen'][:, 0] + .35, geo['cen'][:, 1] - 18.8) < 1.35
    assert not set(geo['M'][d]) & {'GRAVEL', 'STONE', 'PLASTER'} and (geo['M'][d] == 'BARKOLIVE').sum() > 0


def test_ficus_potati(p6):
    leaves = inst_pos(p6, 'leaf_ficus')
    cols = [c for c in p6.col if c['name'].startswith('hull_wood_p6_ficus_')]
    assert len(cols) == 4
    for c in cols:
        x, y = np.asarray(c['pts'])[:, :2].mean(0); near = leaves[np.hypot(leaves[:, 0] - x, leaves[:, 1] - y) < 1.8]
        assert len(near) > 150 and near[:, 2].min() >= 1.8 and np.hypot(near[:, 0] - x, near[:, 1] - y).max() <= 1.35


def test_insegne_ale_hop(geo):
    RC = signs_carmen.rects()
    # sull'avenida e sul lato nord, lungo la via al mare (riaperta il 11/12: foto 24 e 34 di Daniele)
    assert sign_faces(geo, RC['alehop']).sum() >= 2 and sign_faces(geo, RC['alehop_blade']).sum() >= 1
    assert sign_faces(geo, RC['alehop_cow']).sum() == 2


# ---------------------------------------------------------------- Task 4: via al mare
def test_lucine_tolte_sopra_le_strade(p6):
    s = string_lights(p6)
    assert (in_box(s, -13.0, 23.2, 17.0, 29.0)).sum() == 0


def test_striscia_tattile(geo):
    o = in_box(geo['cen'], 1.8, 29.75, 21.35, 28.65) & (geo['M'] == 'SLABS') & (np.abs(geo['Tn'][:, :3] - np.array([0xc9, 0xa3, 0x5b]) / 255).max(1) < .07)
    assert o.sum() >= 40 and geo['cen'][o, 1].min() > 24.6 and geo['cen'][o, 1].max() < 25.6


def test_cartelloni_in_strada(geo):
    RC = signs_carmen.rects()
    assert sign_faces(geo, RC['hoplaco_board']).sum() >= 2 and sign_faces(geo, RC['ofertas_stand']).sum() >= 2


# ---------------------------------------------------------------- Task 5: negozi ai due lati della via
# dal 11/12 il marchio del supermercato e' il logo col dinosauro e la scritta (foto 24 di Daniele), non la sola scritta 'hiperdino'
NEGOZI = ['makhoul', 'mantra', 'mantra_lotus', 'gorilla_badge', 'gorilla_info', 'supermarket', 'hiperdino_logo',
          'fresh_cut', 'snacks_corner', 'anno2011']


@pytest.mark.parametrize('nome', NEGOZI)
def test_insegne_dei_negozi(geo, nome):
    assert sign_faces(geo, signs_carmen.rects()[nome]).sum() >= 1


def test_insegne_leggibili_dal_davanti(geo):
    q = (geo['M'] == 'SIGN_CARMEN') & (np.abs(geo['nrm'][:, 2]) < .3)
    for i in np.where(q)[0]:
        v = geo['V'][geo['F'][i]]; n = geo['nrm'][i]; destra = np.cross(-n, [0, 0, 1])
        assert np.dot(v[1] - v[0], destra) > 0 and (v[3] - v[0])[2] > 0       # non specchiata, non capovolta


# ---------------------------------------------------------------- Task 6: Bossa Beach come nel video
def test_bossa_come_nel_video(geo, p6):
    RC = signs_carmen.rects()
    for n in ('bossa_plank', 'bossa_menu', 'bossa_flag'):
        assert sign_faces(geo, RC[n]).sum() >= 1, n
    assert (in_box(geo['cen'], 24.2, 28.2, 21.3, 23.7) & (geo['M'] == 'GLASS')).sum() >= 6     # veranda di vetro
    assert any(np.asarray(c['pts'])[:, 0].min() <= 24.4 and np.asarray(c['pts'])[:, 0].max() >= 28.0
               and np.asarray(c['pts'])[:, 1].max() >= 23.4 for c in p6.col if 'bossa' in c['name'])
    s = string_lights(p6)
    assert in_box(s, 24.2, 28.3, 21.3, 23.7).sum() == 0                                       # via le lucine della pergola


def test_ombrellone_a_righe():
    from olw import props_fabric as PF
    t = {tuple(np.round(x[:3], 2)) for x in PF.parasol(seed=1, stripes=('#f4f2ec', '#1b1b1b')).arrays()[4]}
    assert any(max(c) < .15 for c in t) and any(min(c) > .85 for c in t)


# ---------------------------------------------------------------- Task 7: trovato guardando il codice — i muri RENDER devono usare la tinta dell'intonaco
def test_muri_render_tinti_e_puliti(geo):
    """I muri RENDER di W1–W3 tengono il colore dello stile (crema W1, bianco W2–W3) e restano puliti alla base."""
    z = geo['cen'][:, 2]; r = in_box(geo['cen'], *ZONE['ovest_W1_W3']) & (geo['M'] == 'RENDER')
    mid = r & (z > 1.0) & (z < 2.5); base = r & (z < .4)
    assert mid.sum() > 100 and base.sum() > 20
    br = geo['Tn'][mid, 2] / np.maximum(geo['Tn'][mid, 0], 1e-6)
    assert (np.abs(br - 1.0) < .003).mean() < .05            # non un grigio neutro uguale per tutti
    assert np.percentile(geo['Tn'][base, 3], 90) < .12       # niente sporco alla base


def test_ficus_chioma_piena():
    """La chioma del ficus potato è piena anche ai fianchi (non due dischi impilati): >= 10% delle foglie
    tra il taglio e il centro della chioma (il campionamento vecchio, solo calotta + fondo piatto, dava 0%)."""
    from olw import plants_canarie as PLC
    h, r = 3.7, 1.2; c = .85 * r; zc = h - c
    m = np.asarray(PLC.clipped_ficus(seed=660, h=h, r=r).inst['leaf_ficus'].m)[:, :3, 3]
    z_cut = m[:, 2].min()
    assert ((m[:, 2] > z_cut + .25) & (m[:, 2] < zc)).mean() >= .10


def test_facciate_della_via_suddivise(geo):
    """Le facciate RENDER dei negozi della via (Makhoul, Mantra, Gorilla, Bossa) hanno facce di al massimo 1 m: la luce
    si cuoce per vertice, e una faccia sola con gli angoli contro i vicini viene scura tutta (foto del tramonto)."""
    q = in_box(geo['cen'], 10.5, 28.3, 21.2, 21.45) & (geo['M'] == 'RENDER') & (geo['nrm'][:, 1] > .9)
    assert q.sum() >= 4 * 30                                    # le quattro facciate ci sono (prima erano 4 facce in tutto)
    P = geo['V'][geo['idx'][q]]
    assert np.linalg.norm(P - np.roll(P, -1, axis=1), axis=2).max() <= 1.0


def test_bossa_si_vede_dalla_via(geo):
    """Dall'altro lato della via (y 27,6, occhi a 1,65 m) l'insegna del Bossa si vede intera sopra la veranda e la vela
    delle bandiere intera sopra la casetta, come in v_00350 (nelle prime foto la veranda copriva metà insegna)."""
    RC = signs_carmen.rects(); V, idx, cen, M = geo['V'], geo['idx'], geo['cen'], geo['M']

    def sopra(y_p, z_p, y_bordo, z_bordo, y_occhio=27.6, z_occhio=1.65):      # la retta occhio -> punto passa sopra il bordo?
        t = (y_occhio - y_bordo) / (y_occhio - y_p)
        return z_occhio + t * (z_p - z_occhio) > z_bordo
    tavola = V[idx[sign_faces(geo, RC['bossa_plank'])]].reshape(-1, 3)
    tetto = V[idx[in_box(cen, 24.2, 28.3, 21.45, 23.8) & (M == 'RENDER')]].reshape(-1, 3)
    assert sopra(tavola[:, 1].mean(), tavola[:, 2].min(), tetto[:, 1].max(), tetto[:, 2].max()), 'insegna coperta dalla veranda'
    vela = V[idx[sign_faces(geo, RC['bossa_flag'])]].reshape(-1, 3)
    x0, x1 = vela[:, 0].min() - .3, vela[:, 0].max() + .3                       # solo quello che sta davanti alle vele
    casa = V[idx[in_box(cen, x0, x1, 20.7, 21.45) & (M != 'SIGN_CARMEN')]].reshape(-1, 3)
    assert sopra(vela[:, 1].mean(), vela[:, 2].min(), casa[:, 1].max(), casa[:, 2].max()), 'vela coperta dalla casetta'


VETRINE_VIA = [(11.15, 14.65), (15.65, 19.55), (20.45, 23.75), (24.55, 27.85)]      # Makhoul, Mantra, Gorilla, Bossa


@pytest.mark.parametrize('x0, x1', VETRINE_VIA)
def test_vetrine_della_via_aperte(geo, x0, x1):
    """Dietro il vetro delle vetrine della via ci sono gli scaffali, non il muro: nessuna faccia di muro rivolta alla via nel
    vano (prima il blocco del muro le chiudeva dentro e, cotto bianco, il vetro sembrava un pannello bianco)."""
    c = geo['cen']; vano = in_box(c, x0 + .2, x1 - .2, 20.95, 21.335) & (c[:, 2] > .3) & (c[:, 2] < 2.3)
    assert (vano & (geo['nrm'][:, 1] > .9) & np.isin(geo['M'], ['RENDER', 'WHITEWASH', 'PLASTER'])).sum() == 0
    assert (in_box(c, x0, x1, 20.8, 21.3) & (geo['M'] == 'CERAMIC')).sum() > 0                   # gli scaffali con i vasi
