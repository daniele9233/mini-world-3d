# -*- coding: utf-8 -*-
"""Concept art originali (locali, gratis) con ComfyUI + FLUX.2 Klein. Uso: python gen_concepts.py <nomi|all> <semi>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
from comfy_api import upload, graph, run, fetch
OUT = os.path.join(HERE, '..', 'assets', 'references', 'concept'); os.makedirs(OUT, exist_ok=True)
AV = os.path.join(HERE, '..', '..', 'personaggi', 'lei', 'avatar', 'cand')
BASE = ("Frame from a contemporary 3D animated feature film for adults, stylized realism: slightly simplified elegant shapes but fully realistic materials, believable human-scale "
        "architecture and proportions, physically based rendering, global illumination. Original Mediterranean Italian little town: weathered ochre, cream, faded salmon and sienna plaster, "
        "travertine trims, terracotta barrel roof tiles with moss, sage-green and dusty-blue wooden louvered shutters, wrought iron balconies with geraniums, climbing wisteria and bougainvillea, "
        "grey-brown basalt cobblestones with grass in the joints. ")
LIGHT = ("Golden hour: low warm sun raking from the side, long soft shadows, cool blue-violet ambient shadows, warm bounce light on the walls, thin golden haze, filmic contrast, natural saturation. ")
END = "No text, no letters, no signs, no logos, no watermark. Pixar-style 3D animation, soft cinematic lighting, shallow depth of field."
P = {
 '1_pianeta': ([], "Wide shot of a whole tiny spherical planet floating in a soft golden and pale blue evening sky with thin clouds around it. The little planet is densely covered: on top a round stone "
   "piazza with a travertine fountain surrounded by tall narrow town houses and a slender bell tower, narrow streets flowing down the curve, a small harbour with a white lighthouse, sandy beach and "
   "turquoise sea wrapping one side, a park with umbrella pines, cypresses and a small lake with a little stone bridge, a hill with a lantern-lit terrace, a tiny railway station. Strong curvature, rich fine detail. " + LIGHT),
 '2_piazza': ([], "Eye-level wide view of an intimate romantic Italian piazza at sunset. In the centre an old round travertine fountain with two basins and running water. Around it eight different tall narrow "
   "buildings of three and four floors, each with its own colour, cornices, deep-set windows, shutters and balconies; on the left a trattoria with outdoor tables, white tablecloths and a vine pergola; on the right a small café "
   "with a striped cream awning and bistro chairs; a narrow alley between the buildings lets the sun in; terracotta pots with lemon trees, iron lamp posts with warm lanterns, strings of small warm bulbs crossing the square. " + LIGHT),
 '3_strada': ([], "Eye-level view down a narrow curved Mediterranean street with small restaurants and shops, gently climbing, stone steps on one side, flower boxes, climbing bougainvillea over a doorway, café tables, "
   "a parked vintage bicycle, hanging iron lanterns, linen drying high above between the facades, deep soft shadow in the street and a strip of warm sun on the upper walls and roofs. " + LIGHT),
 '4_spiaggia': ([], "View from a stone seaside promenade with a low parapet, iron lamps and tamarisk trees, over a small sandy cove with gentle transparent turquoise waves, smooth limestone rocks, a little harbour with wooden "
   "boats, a white and cream lighthouse on a rocky point, pastel houses climbing the hillside behind. Sun very low above the sea, glittering reflections. " + LIGHT),
 '5_parco': ([], "Romantic park with a small calm lake, a little arched stone bridge, gravel path with a wooden bench, weeping willow, umbrella pines, cypresses, hydrangeas, lavender and roses, "
   "paper lanterns hanging from the branches starting to glow, reflections on the water, light rays through the leaves. " + LIGHT),
 '6_terza_persona': (['corpo2_s3.png'], "Third person video-game style camera three metres behind the young woman of reference image 1, seen from behind at shoulder height while she walks into an Italian piazza at sunset: dark brown curly hair gathered "
   "in a voluminous messy bun with loose ringlets on the nape, cream blouse with puffed shoulders, blue straight jeans, white sneakers, adult body proportions. In front of her a travertine fountain, tall weathered ochre and salmon houses with "
   "green shutters, café tables, iron lamps, potted lemon trees, cobblestones with long shadows. She is in the lower centre of the frame. " + LIGHT),
 '7_notte': ([], "Eye-level view of the same intimate Italian piazza at night in blue hour: deep blue sky with first stars, warm light from windows and iron lanterns, strings of small warm bulbs, wet-looking stones with soft reflections, "
   "travertine fountain lit from within, candles on the trattoria tables, quiet and intimate. Cool blue ambient light against warm amber lamps, controlled contrast. "),
}
def main():
    names = list(P) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    for k in names:
        refs, pr = P[k]; up = [upload(os.path.join(AV, r)) for r in refs]
        for s in [int(x) for x in sys.argv[2].split(',')]:
            fetch(run(graph(up, BASE + pr + END, s, 1536, 864, prefix='olw')), os.path.join(OUT, f'{k}_s{s}.png')); print(k, s, flush=True)
main()
