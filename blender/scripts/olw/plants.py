# -*- coding: utf-8 -*-
"""OLW vegetation: public API.

Every builder returns a `Plant` authored around its own origin (base centre on the ground / pot soil, front -Y, up +Z,
wall things: wall plane y=0, protruding to -Y). `density` 1.0 = hero, 0.5 = far (fewer, larger leaf clusters).

    Plant.static : Geo   wood (BARK / BARKPINE / BARKOLIVE, tint mask 0 = rigid), green stems (LEAF, small mask), cores...
    Plant.inst   : dict  template name -> core.Instances (matrices (4,4), tints sRGB + alpha 0 = unused)
    Plant.merge(other, matrix=None) / Plant.placed(matrix) / Plant.tris() / Plant.counts() / Plant.report() / Plant.flat()

TEMPLATES: name -> Geo, shared by all plants (built once, lazily; iterating builds them all). Real geometry, no alpha.
    Leaves / flowers: stem at (0,0,0), growth +Y, upper side +Z. Tint alpha = wind flexibility (0 at the stem, 1 at the tips).
    leaf_* and colourable flowers (petal_geranium*, head_hydrangea, flower_petunia, flower_oleander, flower_rose, bud_rose,
    bract_bougainvillea) have near-white RELATIVE colours: the instance tint is the real colour. Fruits, racemes, lavender
    spikes, daisies, grapes have FIXED colours (instance tint ~white). 'stem_green' is a unit stem along +Y (scale it (r, L, r)).
    GROUND templates grow along +Z instead (grass_a/b/c, weed_dandelion, weed_plantain, weed_fern, moss_patch): scatter them with
    a rotation about Z, or use ground_scatter(points).
Materials used: LEAF, PETAL, GRASS, FOOD, BARK, BARKPINE, BARKOLIVE (all keys of materials.json).
"""
from .plants_core import Plant, flatten
from .plants_templates import TEMPLATES, REG
from .plants_trees import lemon_tree
from .plants_trees2 import olive_tree, cypress, stone_pine
from .plants_shrubs import oleander, boxwood
from .plants_pots import (hydrangea, lavender, rosemary, fern, agave_or_aloe, geranium, geranium_box, petunia_box,
                          hanging_wisteria, potted_mix, ground_scatter, ground_tint, GROUND_MIX)
from .plants_climb import climber, pergola_vine, KIND as CLIMBER_KINDS

GROUND_TEMPLATES = ('grass_a', 'grass_b', 'grass_c', 'weed_dandelion', 'weed_plantain', 'weed_fern', 'moss_patch')
GRASS_TEMPLATES = GROUND_TEMPLATES[:3]
WEED_TEMPLATES = GROUND_TEMPLATES[3:6]

__all__ = ['Plant', 'flatten', 'TEMPLATES', 'GROUND_TEMPLATES', 'GRASS_TEMPLATES', 'WEED_TEMPLATES', 'lemon_tree', 'olive_tree', 'cypress', 'stone_pine',
           'oleander', 'boxwood', 'hydrangea', 'lavender', 'rosemary', 'fern', 'agave_or_aloe', 'geranium', 'geranium_box', 'petunia_box',
           'hanging_wisteria', 'potted_mix', 'ground_scatter', 'climber', 'pergola_vine', 'CLIMBER_KINDS']
