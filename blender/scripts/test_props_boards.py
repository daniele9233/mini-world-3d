# -*- coding: utf-8 -*-
"""Board renders of the prop library (pieces in renders/props/_board/, composed into renders/props/board_*.jpg by compose_boards()).
usage: blender -b --factory-startup --python-exit-code 1 -P test_props_boards.py -- fountain,furniture,lights,pots,street"""
import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
from test_props_lib import *
from olw import props as P
from olw import props_util as pu
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
names = (a[0] if a else 'fountain,furniture,lights,pots,street').split(',')
PB = 'board/'

def b_fountain():
    for night in (False, True):
        st = Stage(night=night); f = P.fountain(1); st.add(f['static'], name='fountain', lights=f['lights'], lamp_gain=1.0 if night else .2)
        for w in f['water']: st.add(w, name='water')
        sg = Geo()
        for s in f['streams']: sg.merge(tube(s['points'], s['width'] * .5 * np.linspace(1.0, .55, len(s['points'])), 'WATER', hexc('#e8f4f2', .3), 8))
        st.add(sg, name='streams'); st.scale_man(3.0, -1.5)
        if night: st.shot(PB + 'f_night', (2.6, -7.6, 1.6), (0, 0, 1.1), 38, (960, 720)); continue
        st.shot(PB + 'f_a', (1.5, -8.2, 1.75), (0, 0, 1.15), 40, (960, 720)); st.shot(PB + 'f_b', (-6.2, 4.2, 3.4), (0, 0, .9), 38, (960, 720))
        st.shot(PB + 'f_c', (-.35, -3.55, 1.50), (0, -.6, 1.05), 40, (960, 720)); st.shot(PB + 'f_d', (-.9, -1.75, 1.55), (0, 0, 1.75), 42, (960, 720))

def b_furniture():
    st = Stage(); x = -2.9
    for fn, kw in ((P.bistro_chair, dict(seed=1)), (P.wicker_chair, dict(seed=2)), (P.iron_folding_chair, dict(seed=3)), (P.iron_folding_chair, dict(seed=4, slat='iron'))): st.add(fn(**kw), T(x, 0, 0) @ Rz(.35)); x += .62
    st.add(P.stacked_chairs(1), T(-.3, .3, 0) @ Rz(.5)); st.add(P.cafe_table_round(1), T(.55, -.1, 0)); st.add(P.breakfast(2, z=.740), T(.55, -.1, 0)); st.add(P.iron_folding_table(1), T(1.45, .1, 0))
    st.add(P.cafe_table_square(1), T(2.45, -.1, 0) @ Rz(.15)); st.add(P.tableware(1, z=.743), T(2.45, -.1, 0) @ Rz(.15)); st.add(P.cafe_table_round(2, r=.40, cloth='#c98f96'), T(3.6, .1, 0))
    st.add(P.bench_wood_iron(1), T(-1.4, 1.6, 0)); st.add(P.bench_stone(1), T(.6, 1.7, 0)); st.add(P.parasol(1), T(2.9, 2.0, 0)); st.scale_man(-3.6, .3)
    st.shot(PB + 'fu_a', (0.2, -6.4, 2.0), (.2, .5, .6), 36, (1600, 760)); st.shot(PB + 'fu_b', (1.75, -1.35, 1.42), (2.45, -.1, .74), 40, (800, 720)); st.shot(PB + 'fu_c', (-2.6, -1.4, 1.2), (-2.0, 0, .45), 40, (800, 720))

def b_lights(night):
    st = Stage(night=night); st.wall(9, 4.5, .9, 0, (.82, .62, .44, .1)); g, l = P.lamp_post(1, 2); st.add(g, T(-3.0, -1.2, 0), lights=l, lamp_gain=1.0 if night else .3); g, l = P.lamp_post(2, 0); st.add(g, T(-1.6, -1.0, 0), lights=l, lamp_gain=1.0 if night else .3)
    for x, kw in ((-.5, dict(seed=1)), (.4, dict(seed=2, style='stand')), (1.3, dict(seed=3, sides=6, arm=.45))): g, l = P.wall_lantern(**kw); st.add(g, T(x, .9, 2.2), lights=l, lamp_gain=1.0 if night else .3)
    g, l = P.hanging_lamp(1); st.add(g, T(2.4, .2, 2.6), lights=l, lamp_gain=1.0 if night else .3); g, l = P.hanging_lamp(2, kind='enamel'); st.add(g, T(3.1, .2, 2.6), lights=l, lamp_gain=1.0 if night else .3)
    g, l = P.string_lights((-3.8, .2, 3.2), (3.8, .2, 3.3), .45, 20); st.add(g, lights=l, lamp_gain=1.0 if night else .3); st.scale_man(-4.0, -.6)
    st.shot(PB + ('li_night' if night else 'li_day'), (-.3, -10.8, 2.1), (-.3, 0, 1.95), 30, (1600, 760), exposure=.6 if night else 0)
    if not night: st.shot(PB + 'li_c', (-2.3, -3.0, 2.9), (-3.0, -1.2, 3.0), 40, (800, 720)); st.shot(PB + 'li_d', (.1, -1.2, 2.2), (.4, .4, 2.2), 40, (800, 720))

def b_pots():
    st = Stage(); x = -2.4
    for k, (kind, size) in enumerate((('classic', .45), ('festoon', .62), ('bell', .40), ('bowl', .24), ('orcio', .80), ('cylinder', .42), ('classic', .30), ('festoon', .40))):
        g = P.terracotta_pot(kind, size, k); lo, hi = g.bounds(); st.add(g, T(x + hi[0], 0, 0)); x += hi[0] * 2 + .14
    st.add(P.planter_box(.9, 1), T(-1.6, -1.0, 0)); st.add(P.stone_planter(1), T(-.2, -1.0, 0)); st.add(P.wooden_barrel_planter(1), T(1.0, -1.0, 0)); st.add(P.planter_box(.6, 2), T(2.1, -1.0, 0)); st.scale_man(3.05, .5)
    st.shot(PB + 'po_a', (0.2, -4.8, 1.75), (.2, -.3, .3), 36, (1600, 760)); st.shot(PB + 'po_b', (-1.0, -2.1, 1.05), (-.85, 0, .30), 40, (800, 720)); st.shot(PB + 'po_c', (.7, -2.6, 1.1), (.6, -1.0, .25), 40, (800, 720))

def b_street():
    st = Stage(); st.wall(10, 4.0, .0, 0)
    for k, kind in enumerate(('lemons', 'oranges', 'tomatoes', 'peaches')): st.add(P.fruit_crate(kind, k), T(-4.2 + k * .56, -.8, 0) @ Rz(.04 * k))
    st.add(P.flower_bucket(1), T(-1.75, -.55, 0)); st.add(P.flower_bucket(2, kind='yellow'), T(-1.40, -.75, 0)); st.add(P.chalkboard(1), T(-.85, -.75, 0) @ Rz(.25)); st.add(P.ladder(2.0, 1), T(-.2, -.45, 0) @ Rx(-.22)); st.add(P.broom(1), T(.22, -.12, 0) @ Rx(-.12))
    st.add(P.bicycle(1, lean=.20), T(1.25, -.42, 0)); st.add(P.cat_sleeping(1), T(2.6, -.9, 0) @ Rz(.6)); st.add(P.cat_bowl(1), T(2.95, -.45, 0)); st.add(P.pigeon('stand', 1), T(2.2, -1.6, 0) @ Rz(.8)); st.add(P.pigeon('peck', 2), T(2.55, -1.75, 0) @ Rz(-2.2))
    st.add(P.watering_can(1), T(3.6, -.6, 0) @ Rz(2.4)); st.add(P.doormat('rag', seed=2), T(4.3, -.4, 0)); st.add(P.letterbox(1), T(3.9, 0, 1.2)); st.add(P.awning(2.2, 1.0, ('#ece2cf', '#35584a'), .2, 2), T(3.6, 0, 3.0))
    st.add(P.window_grille(.8, 1.1, 'belly', 1), T(-3.4, 0, 1.7)); st.add(P.window_grille(.7, 1.0, 'scroll', 2), T(-2.2, 0, 1.7)); g, l = P.shrine_niche(1); st.add(g, T(-.9, 0, 1.75), lights=l, lamp_gain=.3)
    st.add(P.knocker(1), T(.3, 0, 1.3)); st.add(P.bell_pull(1), T(.75, 0, 1.75)); st.add(P.tie_ring(1), T(2.0, 0, .9)); st.add(P.shutter_holder(1), T(2.3, 0, 1.5)); st.add(P.cable([(-4.9, -.02, 3.3), (-1.5, -.02, 3.4), (1.8, -.02, 3.3), (4.9, -.02, 3.5)]))
    st.add(P.downspout_bracket(seed=1), T(4.85, 0, 1.0)); st.add(pu.rod(np.array([[4.85, -.095, 0], [4.85, -.095, 3.6]]), .055, 'METAL', hexc('#6b4f3f', .3), 14)); st.add(P.drain_grate(seed=1), T(-.6, -1.9, .001)); st.add(P.manhole(seed=1), T(.6, -2.2, .001))
    st.add(P.bollard(1), T(-2.6, -2.0, 0)); st.add(P.bollard(2, kind='iron'), T(-2.1, -2.1, 0)); st.add(P.hitching_stone(1), T(1.6, -1.9, 0)); st.add(P.laundry_line((-4.6, -2.6, 3.7), (.5, -2.6, 3.75), 1)); st.scale_man(-1.25, -1.45)
    st.shot(PB + 'st_a', (0, -8.2, 2.0), (0, -.7, 1.4), 36, (1600, 760)); st.shot(PB + 'st_b', (-3.4, -2.4, 1.3), (-3.3, -.8, .3), 40, (800, 720)); st.shot(PB + 'st_c', (1.6, -2.9, 1.1), (1.8, -.7, .4), 40, (800, 720))
    st2 = Stage(); st2.add(P.pergola(3.0, 2.2, 2.5, 1), T(-1.8, 0, 0)); st2.add(P.pergola(2.4, 1.8, 2.4, 2, kind='iron', wall=True), T(1.9, .2, 0)); st2.wall(3, 3, 1.1, 1.9); st2.scale_man(-.1, -1.6); st2.shot(PB + 'st_d', (-.2, -6.8, 1.9), (0, 0, 1.4), 36, (800, 720))

for n in names:
    t = time.time(); print('BOARD', n, flush=True)
    if n == 'lights': b_lights(False); b_lights(True)
    else: globals()['b_' + n]()
    print('  done', round(time.time() - t, 1), flush=True)
