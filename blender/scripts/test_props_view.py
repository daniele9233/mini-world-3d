# -*- coding: utf-8 -*-
"""Generic prop viewer. args: scene names (comma list) [--bf backfaces in red] [--night]"""
import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
from test_props_lib import *
from olw import props_util as pu
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
names = a[0].split(','); bf = '--bf' in a; night = '--night' in a; SUF = ('_bf' if bf else '') + ('_night' if night else '')

def B(fn, *ar, **kw):
    t = time.time(); r = fn(*ar, **kw); g = r[0] if isinstance(r, tuple) else r; lo, hi = g.bounds()
    print(f'  {fn.__name__:22s} tris {g.tris():6d}  {time.time() - t:5.2f} s  lo {np.round(lo, 2).tolist()} hi {np.round(hi, 2).tolist()}', flush=True); return r
def stage(**kw): return Stage(backface=bf, night=night, **kw)

def s_lights():
    from olw import props_lights as pl
    st = stage(); g, l = B(pl.lamp_post, 1, 2); st.add(g, T(0, 0, 0), lights=l, lamp_gain=.6); g, l = B(pl.lamp_post, 2, 0); st.add(g, T(1.6, .3, 0), lights=l, lamp_gain=.6); st.scale_man(-1.3, 0)
    st.shot('lights_post' + SUF, (-1.2, -6.2, 1.7), (.3, 0, 1.75), 40, (900, 900)); st.shot('lights_post_top' + SUF, (-.9, -1.9, 2.6), (0, 0, 2.95), 40, (900, 900)); st.shot('lights_post_base' + SUF, (-.7, -1.7, 1.2), (0, 0, .55), 40, (900, 900))
def s_wall():
    from olw import props_lights as pl
    st = stage(); st.wall(6, 4, 0, 0)
    for x, z, kw in ((-.75, 2.0, dict(seed=1)), (0.05, 2.0, dict(seed=2, style='stand')), (.80, 2.0, dict(seed=3, sides=6, arm=.45))): g, l = B(pl.wall_lantern, **kw); st.add(g, T(x, 0, z), lights=l, lamp_gain=.6)
    g, l = B(pl.hanging_lamp, 1); st.add(g, T(-1.35, -.4, 2.3), lights=l, lamp_gain=.6); g, l = B(pl.hanging_lamp, 2, kind='enamel'); st.add(g, T(1.4, -.4, 2.3), lights=l, lamp_gain=.6)
    g, l = B(pl.string_lights, (-2, -.5, 2.5), (2, -.5, 2.55), .35, 12); st.add(g, lights=l, lamp_gain=.4); st.shot('lights_wall' + SUF, (-.9, -3.4, 1.65), (0.02, 0, 1.95), 45, (1280, 800)); st.shot('lights_wall_close' + SUF, (-1.25, -1.35, 1.75), (-.75, -.25, 1.85), 40, (900, 900))

def s_chairs():
    from olw import props_furniture as f
    st = stage()
    for x, fn, kw, rz in ((-1.35, f.bistro_chair, dict(seed=1), .35), (-.45, f.wicker_chair, dict(seed=2), -.3), (.45, f.iron_folding_chair, dict(seed=3), .5), (1.3, f.iron_folding_chair, dict(seed=4, slat='iron'), math.pi + .4)): st.add(B(fn, **kw), T(x, 0, 0) @ Rz(rz))
    st.scale_man(2.2, .6); st.shot('furn_chairs' + SUF, (-.9, -3.1, 1.55), (.15, 0, .42), 35, (1280, 800)); st.shot('furn_chair_thonet' + SUF, (-1.9, -1.25, 1.0), (-1.35, 0, .47), 40, (900, 900)); st.shot('furn_chair_wicker' + SUF, (-.95, -1.2, 1.05), (-.45, 0, .47), 40, (900, 900)); st.shot('furn_chair_iron' + SUF, (.0, -1.25, 1.05), (.5, 0, .45), 40, (900, 900))
def s_tables():
    from olw import props_furniture as f
    st = stage()
    for x, y, fn, kw, rz in ((-1.5, 0, f.cafe_table_round, dict(seed=1), 0), (-.35, 0, f.cafe_table_square, dict(seed=1), .2), (.95, 0, f.cafe_table_round, dict(seed=2, r=.40, cloth='#c98f96'), 0), (2.0, .2, f.iron_folding_table, dict(seed=1), .5), (-.3, 1.4, f.cafe_table_square, dict(seed=3, cloth=False), -.2), (1.0, 1.5, f.cafe_table_square, dict(seed=2, w=.8, d=1.2, color='#e9ddd0'), .1)): st.add(B(fn, **kw), T(x, y, 0) @ Rz(rz))
    st.scale_man(-2.4, .8); st.shot('furn_tables' + SUF, (-1.1, -3.6, 1.65), (.2, .3, .45), 35, (1280, 800)); st.shot('furn_table_cloth' + SUF, (-.9, -1.55, 1.15), (-.35, 0, .55), 35, (900, 900)); st.shot('furn_table_marble' + SUF, (-1.9, -1.3, 1.15), (-1.5, 0, .45), 35, (900, 900))
def s_benches():
    from olw import props_furniture as f
    st = stage(); st.add(B(f.bench_wood_iron, 1), T(-1.0, 0, 0)); st.add(B(f.bench_stone, 1), T(1.0, 0, 0)); st.add(B(f.stacked_chairs, 1), T(2.5, .3, 0) @ Rz(.4)); st.scale_man(-2.3, .6); st.shot('furn_benches' + SUF, (-.8, -3.6, 1.5), (.3, 0, .45), 35, (1280, 720)); st.shot('furn_bench_close' + SUF, (-2.1, -1.5, 1.1), (-1.2, 0, .45), 35, (900, 900)); st.shot('furn_bench_stone' + SUF, (.1, -1.5, 1.0), (1.0, 0, .3), 35, (900, 900))

def s_pots():
    from olw import props_pots as pp
    st = stage(); x = -1.6
    for k, (kind, size) in enumerate((('classic', .45), ('festoon', .62), ('bell', .40), ('bowl', .24), ('orcio', .80), ('cylinder', .42), ('classic', .28))):
        g = B(pp.terracotta_pot, kind, size, k); lo, hi = g.bounds(); st.add(g, T(x + hi[0], 0, 0)); x += hi[0] * 2 + .12
    st.add(B(pp.planter_box, .9, 1), T(-1.1, -.9, 0)); st.add(B(pp.stone_planter, 1), T(.2, -.9, 0)); st.add(B(pp.wooden_barrel_planter, 1), T(1.2, -.9, 0)); st.scale_man(-2.4, .4)
    st.shot('pots_all' + SUF, (0.2, -4.2, 1.6), (.3, 0, .3), 35, (1280, 720)); st.shot('pots_close' + SUF, (-.9, -1.5, 1.05), (-.75, 0, .32), 35, (900, 900)); st.shot('pots_close2' + SUF, (.9, -2.0, 1.15), (1.0, -.5, .30), 35, (900, 900))

def s_tableware():
    from olw import props_table as tw, props_furniture as f
    st = stage(); st.add(f.cafe_table_square(1, w=.8, d=.8)); g, l = B(tw.tableware, 1, z=.743, lights=True); st.add(g, lights=l, lamp_gain=.5)
    st.add(f.cafe_table_round(1), T(1.1, 0, 0)); st.add(B(tw.breakfast, 1, z=.740), T(1.1, 0, 0)); st.add(f.bistro_chair(1), T(0, -.55, 0)); st.add(f.bistro_chair(2), T(0, .55, 0) @ Rz(math.pi))
    st.shot('table_dinner' + SUF, (-.55, -.95, 1.35), (0, 0, .78), 40, (1280, 800)); st.shot('table_breakfast' + SUF, (.75, -.65, 1.20), (1.1, 0, .77), 40, (900, 900)); st.shot('table_both' + SUF, (.3, -2.3, 1.6), (.5, 0, .6), 35, (1280, 720))

def s_fabric():
    from olw import props_fabric as fb
    st = stage(); st.wall(9, 4.5, 0, 0); st.add(B(fb.awning, 2.4, 1.1, ('#efe6d6', '#b8242f'), .24, 1), T(-2.2, 0, 3.0)); st.add(B(fb.awning, 1.8, 1.0, ('#ece2cf', '#35584a'), .20, 2), T(1.0, 0, 2.9))
    st.add(B(fb.parasol, 1), T(3.2, -2.0, 0)); st.add(B(fb.parasol, 2, open_=False, base='stone'), T(4.6, -1.0, 0)); st.add(B(fb.laundry_line, (-4.0, -2.5, 3.9), (1.5, -2.5, 3.95), 1)); st.add(B(fb.bunting, (-4, -3.5, 3.6), (2, -3.5, 3.6), 1)); st.scale_man(-1.0, -1.6)
    st.shot('fabric_all' + SUF, (-.3, -8.5, 1.7), (.2, -1.0, 2.2), 32, (1280, 720)); st.shot('fabric_awning' + SUF, (-1.0, -3.4, 1.6), (-2.0, -.5, 2.6), 35, (900, 900)); st.shot('fabric_laundry' + SUF, (-2.3, -5.5, 1.6), (-1.5, -2.5, 3.3), 40, (1280, 720)); st.shot('fabric_parasol' + SUF, (2.0, -5.2, 1.6), (3.6, -1.6, 1.4), 35, (900, 900))

def s_street():
    from olw import props_street as ps
    st = stage(); st.wall(8, 3.2, .0, 0)
    for k, kind in enumerate(('lemons', 'oranges', 'tomatoes', 'peaches')): st.add(B(ps.fruit_crate, kind, k), T(-2.6 + k * .56, -1.0, 0) @ Rz(.05 * k))
    st.add(B(ps.crate, seed=7), T(-2.3, -1.6, 0)); st.add(B(ps.flower_bucket, 1), T(-.25, -.75, 0)); st.add(B(ps.flower_bucket, 2, kind='yellow'), T(.12, -.95, 0)); st.add(B(ps.chalkboard, 1), T(.75, -.9, 0) @ Rz(.3))
    st.add(B(ps.ladder, 2.0, 1), T(1.5, -.45, 0) @ Rx(-.22)); st.add(B(ps.broom, 1), T(1.95, -.12, 0) @ Rx(-.12)); st.add(B(ps.watering_can, 1), T(2.3, -.7, 0) @ Rz(2.4)); st.add(B(ps.letterbox, 1), T(2.8, 0, 1.2))
    st.add(B(ps.doormat, 'coir', seed=1), T(-1.2, -.25, 0)); st.add(B(ps.doormat, 'rag', seed=2), T(3.3, -.6, 0)); st.add(B(ps.cat_bowl, 1), T(2.6, -.35, 0))
    st.add(B(ps.knocker, 1), T(-1.4, 0, 1.15)); st.add(B(ps.knocker, 2, 'drop', 'IRON'), T(-1.0, 0, 1.15)); st.add(B(ps.bell_pull, 1), T(-.6, 0, 1.6)); st.add(B(ps.tie_ring, 1), T(-.2, 0, .9)); st.add(B(ps.shutter_holder, 1), T(.2, 0, 1.6))
    st.add(B(ps.window_grille, .8, 1.1, 'belly', 1), T(-2.2, 0, 1.4)); st.add(B(ps.window_grille, .7, 1.0, 'diamond', 2), T(3.4, 0, 1.4)); st.add(B(ps.drain_grate, seed=1), T(-.5, -1.9, .001)); st.add(B(ps.manhole, seed=1), T(.6, -2.1, .001))
    st.add(B(ps.bollard, 1), T(-1.4, -2.2, 0)); st.add(B(ps.bollard, 2, kind='iron'), T(-1.0, -2.3, 0)); st.add(B(ps.hitching_stone, 1), T(1.7, -1.9, 0)); g, l = B(ps.shrine_niche, 1); st.add(g, T(1.0, 0, 1.75), lights=l, lamp_gain=.4)
    st.add(B(ps.cable, [(-3.9, -.02, 2.9), (-1.5, -.02, 2.95), (1.0, -.02, 2.9), (3.9, -.02, 3.0)])); st.add(B(ps.downspout_bracket, seed=1), T(3.7, 0, 1.0)); st.add(pu.rod(np.array([[3.7, -.095, 0], [3.7, -.095, 3.2]]), .055, 'METAL', hexc('#6b4f3f', .3), 14)); st.scale_man(-3.4, -1.8)
    st.shot('street_all' + SUF, (0, -6.0, 1.8), (0, -.6, 1.0), 35, (1280, 720)); st.shot('street_market' + SUF, (-1.6, -2.6, 1.3), (-1.6, -.9, .3), 40, (1280, 720)); st.shot('street_wall' + SUF, (-.6, -2.2, 1.5), (-.6, 0, 1.35), 40, (1280, 720)); st.shot('street_shrine' + SUF, (1.3, -1.3, 2.0), (1.0, 0, 2.1), 40, (900, 900)); st.shot('street_ground' + SUF, (.0, -3.8, 1.2), (0, -2.0, .1), 40, (1280, 720))

def s_misc():
    from olw import props as P
    st = stage(); st.wall(8, 3.5, .6, 0); st.add(B(P.bicycle, 1, lean=.20), T(-1.6, .25, 0)); st.add(B(P.bicycle, 2, steer=-.3), T(.4, -.9, 0) @ Rz(.5))
    st.add(B(P.cat_sleeping, 1), T(-.6, -1.4, 0) @ Rz(.6)); st.add(B(P.cat_sleeping, 3, 'ginger'), T(1.2, -2.0, 0) @ Rz(-1.2)); st.add(B(P.pigeon, 'stand', 1), T(-.1, -2.2, 0) @ Rz(.8)); st.add(B(P.pigeon, 'peck', 2), T(.25, -2.45, 0) @ Rz(-2.2)); st.add(B(P.pigeon, 'stand', 3), T(-.35, -2.6, 0) @ Rz(2.6))
    st.add(B(P.pergola, 3.0, 2.2, 2.5, 1), T(3.3, -.6, 0)); st.add(B(P.pergola, 2.4, 1.8, 2.4, 2, kind='iron', wall=True), T(-3.4, -.3, 0)); st.scale_man(2.0, -2.4)
    st.shot('misc_all' + SUF, (0, -7.2, 2.0), (0, -.6, .9), 35, (1280, 720)); st.shot('misc_bike' + SUF, (-.7, -2.6, 1.2), (-.7, -.2, .55), 40, (1280, 800)); st.shot('misc_animals' + SUF, (.3, -3.4, .75), (.2, -2.1, .12), 40, (1280, 720)); st.shot('misc_cat' + SUF, (-.75, -2.05, .55), (-.6, -1.4, .08), 45, (900, 900)); st.shot('misc_pigeon' + SUF, (.2, -3.0, .35), (.0, -2.35, .12), 45, (900, 900)); st.shot('misc_pergola' + SUF, (1.8, -4.6, 1.7), (3.3, -.6, 1.6), 35, (1280, 720))

for n in names:
    print('SCENE', n, flush=True); globals()['s_' + n]()
