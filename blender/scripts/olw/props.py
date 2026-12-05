# -*- coding: utf-8 -*-
"""OLW street furniture and props: one import for the set-dressing scripts.

Conventions (docs/CONVENTIONS.md): metres, Z up, origin = base centre, front towards -Y; wall-mounted things: wall plane y=0,
protrude to -Y, origin = fixing point. Builders return a static Geo unless stated; lamps return (Geo, lights) with
lights = [dict(pos=(x,y,z), power=W, color=(r,g,b), radius=m)] in the prop frame. Tint alpha = dirt (FABRIC: wind, LAMP: power,
GLASS: lit, WATER: foam). Everything is deterministic for a given seed.
"""
from .props_fountain import fountain
from .props_lights import lamp_post, wall_lantern, string_lights, hanging_lamp, lantern, bulb, string_bulb
from .props_furniture import (cafe_table_round, cafe_table_square, iron_folding_table, bistro_chair, wicker_chair, iron_folding_chair,
                              stacked_chairs, bench_wood_iron, bench_stone, drape_cloth)
from .props_table import tableware, breakfast, plate, wine_glass, bottle, cutlery, napkin, croissant, candle_jar, flower_vase, espresso_cup, newspaper, basket
from .props_fabric import awning, parasol, laundry_line, bunting, garment, peg
from .props_pots import terracotta_pot, pot_info, planter_box, stone_planter, wooden_barrel_planter, PROFILES as POT_KINDS
from .props_struct import pergola
from .props_street import (fruit_crate, crate, fruit, flower_bucket, chalkboard, ladder, broom, watering_can, letterbox, doormat, cat_bowl,
                           knocker, bell_pull, tie_ring, shutter_holder, window_grille, drain_grate, manhole, bollard, hitching_stone,
                           shrine_niche, cable, downspout_bracket)
from .props_bike import bicycle
from .props_animals import cat_sleeping, pigeon

# builders that return (geo, lights)
WITH_LIGHTS = ('lamp_post', 'wall_lantern', 'string_lights', 'hanging_lamp', 'shrine_niche')

def build_all(seed=1):
    """Build one of everything (timing / smoke test). Returns {name: (tris, seconds)}."""
    import time
    jobs = dict(
        fountain=lambda: fountain(seed)['static'], lamp_post=lambda: lamp_post(seed)[0], wall_lantern=lambda: wall_lantern(seed)[0], string_lights=lambda: string_lights((-2, 0, 3), (2, 0, 3), .4, 12)[0],
        hanging_lamp=lambda: hanging_lamp(seed)[0], cafe_table_round=lambda: cafe_table_round(seed), cafe_table_round_cloth=lambda: cafe_table_round(seed, cloth='#c98f96'), cafe_table_square=lambda: cafe_table_square(seed),
        iron_folding_table=lambda: iron_folding_table(seed), bistro_chair=lambda: bistro_chair(seed), wicker_chair=lambda: wicker_chair(seed), iron_folding_chair=lambda: iron_folding_chair(seed), stacked_chairs=lambda: stacked_chairs(seed),
        bench_wood_iron=lambda: bench_wood_iron(seed), bench_stone=lambda: bench_stone(seed), tableware=lambda: tableware(seed), breakfast=lambda: breakfast(seed), awning=lambda: awning(seed=seed), parasol=lambda: parasol(seed),
        laundry_line=lambda: laundry_line((-3, 0, 4), (3, 0, 4), seed), bunting=lambda: bunting((-3, 0, 4), (3, 0, 4), seed), pergola=lambda: pergola(seed=seed), bicycle=lambda: bicycle(seed), cat_sleeping=lambda: cat_sleeping(seed), pigeon=lambda: pigeon('stand', seed),
        planter_box=lambda: planter_box(seed=seed), stone_planter=lambda: stone_planter(seed), wooden_barrel_planter=lambda: wooden_barrel_planter(seed), fruit_crate=lambda: fruit_crate('lemons', seed), flower_bucket=lambda: flower_bucket(seed),
        chalkboard=lambda: chalkboard(seed), ladder=lambda: ladder(seed=seed), broom=lambda: broom(seed), watering_can=lambda: watering_can(seed), letterbox=lambda: letterbox(seed), doormat=lambda: doormat(seed=seed), cat_bowl=lambda: cat_bowl(seed),
        knocker=lambda: knocker(seed), bell_pull=lambda: bell_pull(seed), tie_ring=lambda: tie_ring(seed), shutter_holder=lambda: shutter_holder(seed), window_grille=lambda: window_grille(seed=seed), drain_grate=lambda: drain_grate(seed=seed),
        manhole=lambda: manhole(seed=seed), bollard=lambda: bollard(seed), hitching_stone=lambda: hitching_stone(seed), shrine_niche=lambda: shrine_niche(seed)[0], cable=lambda: cable([(0, 0, 3), (3, 0, 3.1)]), downspout_bracket=lambda: downspout_bracket(seed=seed))
    for k in POT_KINDS: jobs['pot_' + k] = (lambda k=k: terracotta_pot(k, .45, seed))
    out = {}
    for k, f in jobs.items():
        t = time.time(); g = f(); out[k] = (g.tris(), round(time.time() - t, 3))
    return out
