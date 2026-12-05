# OUR LITTLE WORLD — conventions (read before touching anything)

## What we are building
A small walkable planet (radius **R = 90 m**) telling a couple's love story. First deliverable: ONE Italian piazza of film quality
(vertical slice), playable in the browser (React Three Fiber + Rapier + Ecctrl), third person, spherical gravity.
Visual target: `assets/references/concept/2_piazza_s9.png`, `6_terza_persona_s9.png`, `7_notte_s9.png`
(stylised realism of a contemporary animated feature film for adults: simplified elegant shapes, **fully realistic materials, proportions and light**).
Forbidden: cubes-with-triangle-roofs, cylinder+sphere trees, chibi, visible low-poly facets, flat materials, saturated toy colours, plastic, random scatter,
placeholders, text/letters/logos/brands anywhere. Italian Mediterranean town, adult, romantic.

## Folders and ownership (write ONLY in your own files)
- `blender/scripts/olw/core.py, mats.py, view.py` shared library (do not edit; if you need something, write it in your module).
- `blender/scripts/olw/arch.py, ground.py, layout.py, bake.py, export.py` architecture/terrain/light/export (lead).
- `blender/scripts/olw/plants.py` vegetation. `blender/scripts/olw/props.py` street furniture. `blender/characters/` avatar.
- `src/`, `tests/`, `index.html`, `vite.config.ts` engine.
- `blender/materials/materials.json` material table shared by Blender and web (ask the lead to add keys; use existing keys).
- Textures already processed in `assets/textures/web/` (CC0 Poly Haven). Never download anything, never use paid services.

## Units, axes, frames
Metres. Blender Z up. Each area is authored FLAT in a local tangent frame (x east, y north, z up, origin = area centre on the ground).
At export everything is bent onto the sphere (`core.bend`), then converted to glTF Y-up: (x, y, z) -> (x, z, -y). Planet centre = world origin.
Props/plants are authored around their own origin: base centre at (0,0,0), front facing **-Y**, up +Z. Wall-mounted things: wall plane is y=0,
the object protrudes towards -Y, origin = fixing point.

## Geometry API (`olw.core`)
`Geo` = bag of welded polygon blocks (numpy). `g.add(V,F,mat,tint,uv)`, `g.merge(other, matrix, tint=, mul=, mats=)`, `g.map(fn)`, `g.tint_map(fn)`, `g.tris()`.
Primitives returning Geo: `box(sx,sy,sz,mat,tint,bevel,c)`, `grid`, `lathe(profile,...)`, `tube(path,r,...)`, `sweep(profile,path,...)`, `extrude(poly,depth,...)`,
`disc`, `sphere`, `spiral`, `catmull`, `resample`. Matrices: `T,S,Rx,Ry,Rz,frame,look_frame`. Noise: `noise3,fbm,wobble`. Colours: `hexc('#rrggbb',mask)`, `jitter(rng,c)`.
`Instances(name, template_geo)` + `.put(matrix, tint)` for things repeated many times (leaves, flowers, bulbs, tiles): exported as GPU instancing.
- UVs are in METRES (box projection by default); `materials.json` holds tiles per metre.
- Tint is **sRGB 0..1 RGB + mask alpha**. Meaning of the mask per material is the `m` field (damage / dirt / wind / lit / power). For `wind`: 0 = rigid, 1 = flutters freely.
- For `neutral` materials final albedo = tint x texture x 2 (texture averages 0.5): choose the tint as the real colour you want.
- Smooth shading with 38 degree sharp edges + area-weighted normals: bevel visible edges (1 chamfer segment is enough, `bevel=`) so edges catch light.
- Keep triangle budgets: hero prop 2k-12k, small prop 200-2k, leaf template 4-14 tris, tree 15k-60k (instanced leaves). Never leave visible facets on silhouettes
  that the player sees from 1.5 m: use enough segments (24-48 on round things of 30+ cm).
- Deterministic: every random thing takes a `numpy.random.default_rng(seed)`.

## Test renders (headless, ALWAYS look at your own renders with the Read tool and iterate)
```
cd /d/3dGioia/storyboard/our-little-world
MSYS_NO_PATHCONV=1 /d/programms/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P blender/scripts/<your_test>.py -- <args>
```
In the script: `sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')`, then `from olw import view, mats; from olw.core import *`,
`view.reset(); view.sky(); view.sun(); view.ground()`, `to_object(geo, 'name', mats.get)`, `to_instances(inst, mats.get)`, `view.shot(path, loc, look, lens, samples=48)`.
Renders go in `renders/<area>/`. Use 1280x720 or smaller, 32-64 samples (the GPU is shared: one render at a time, no long bakes unless you own baking).
Windows note: shell commands longer than ~8000 characters are truncated — write files with the Write tool, keep Bash commands short, use absolute paths.

## Palette (sRGB)
Plaster: ochre #d9a862, cream #e8d5b0, faded salmon #d99a7c, sienna #c4754a, dusty pink #d8a898, pale grey-white #ddd6c8, warm yellow #e0b872.
Trims travertine #d8c9ac; basalt setts #57534f..#6f6a66; roof #b5633f..#c98a5e with grey-green lichen. Shutters sage #5f7d5f, deep green #35584a, dusty blue #6f93a8,
aged brown #5b4636. Iron #23201f. Copper gutters #6b4f3f. Terracotta #b8694a. Linen #efe6d6. Accent flowers: geranium red #b8242f, bougainvillea #b02a78, wisteria #8f7ac0.
Foliage is never pure green: olive/grey greens #5f6f3a #4c6238 #7d8a55 with yellow tips.
