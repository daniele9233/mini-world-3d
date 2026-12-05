# ASSET MANIFEST — fonti e licenze

Regola: nessun asset proprietario, nessun personaggio o luogo riconoscibile di film; niente loghi, insegne, scritte. Contenuti privati solo in locale.
**Eccezione decisa da Daniele il 3/12/2026, solo a Corralejo:** le insegne vere dei negozi restano (rifatte da codice con un font libero, mai copiate dalle foto).

## Modelli 3D
| Asset | Origine | Licenza |
| --- | --- | --- |
| Edifici, chiesetta, campanile, selciato, strade, terreno del pianeta, mare | Generati da codice in questo progetto (`blender/scripts/olw/arch.py, town.py, piazza.py, ground.py, planet.py`) | Del progetto |
| Vegetazione (56 modelli base: limoni, ulivi, cipressi, pini, rampicanti, fiori, erba) | Generata da codice (`olw/plants*.py`) | Del progetto |
| Arredo (fontana, lampioni, lanterne, tavoli, sedie, tende, vasi, bici, gatto, piccioni, bucato...) | Generato da codice (`olw/props*.py`) | Del progetto |
| Corralejo, lungomare P3 (pavimento, muro, ringhiera, scalinata, rampa, sabbia, lava, casa, barca, lampioni, insegna) | Generati da codice (`olw/lungomare.py`, `props_canarie.py`, `signs.py`, `town.py`) | Del progetto |
| Gioia (avatar) | Modello approvato da Daniele il 1/12/2026 (`personaggi/lei/avatar/approvata_2026-12-01`), mesh e materiali invariati | Privato |
| Animazioni di Gioia (16 clip) | Generate da codice con IK (`blender/characters/`) | Del progetto |

## Texture (CC0, Poly Haven, scaricate il 1/12/2026 in `assets/textures/src`, rielaborate da `tools/build_textures.py`)
aerial_grass_rock, bark_brown_02, bark_willow, brown_mud_leaves_01, clay_plaster, coast_sand_04, cobblestone_color, cobblestone_floor_08,
distressed_painted_planks, forest_floor, forest_ground_04, grass_path_2, green_rough_planks, medieval_blocks_05, medieval_red_brick, metal_plate_02,
monastery_stone_floor, park_dirt, patterned_clay_plaster, pine_bark, plaster_stone_wall_02, red_plaster_weathered, rock_tile_floor, rocky_terrain_02,
rocky_trail_02, roof_09, rough_linen, rough_pine_door, rough_plaster_03, rustic_stone_wall_02, sandstone_cracks, sandy_gravel, white_rough_plaster,
wood_shutter, wood_table_worn, worn_mossy_plasterwall. Licenza CC0 1.0 (https://polyhaven.com/license). Travertino, maschere di usura e rumori: generati da codice. Per Corralejo (3/12): lastre del lungomare, lava e calce bianca (`whitewash`) generate da codice, nessuna foto usata come texture.

## Font
- DejaVu Serif Bold Italic (insegna «Fogalera» di Corralejo, `olw/signs.py`), dal pacchetto matplotlib. Licenza DejaVu Fonts (libera, derivata da Bitstream Vera).

## Immagini di riferimento (solo studio, non nel prodotto)
- Concept originali generati in locale con FLUX.2 Klein in ComfyUI: `assets/references/concept/`.
- Schermate di messenger.abeto.co per l'analisi tecnica: `screenshots/reference/` (non riusate in alcun modo).
- Corralejo: schermate di Street View in `../riferimenti/luoghi/corralejo/`, solo da guardare; le tavole di confronto in `renders/corralejo/` restano sul PC.

## Audio
Tutto sintetizzato nel browser con WebAudio (nessun file scaricato).

## Librerie
| Pacchetto | Versione | Licenza |
| --- | --- | --- |
| three | 0.187.0 | MIT |
| @react-three/fiber | 9.8.2 | MIT |
| @react-three/drei | 10.7.9 | MIT |
| @react-three/rapier | 2.2.0 | MIT (repo pmndrs) |
| @dimforge/rapier3d-compat | 0.19.2 | Apache-2.0 |
| ecctrl | 2.0.2 | MIT |
| postprocessing | 6.39.6 | Zlib |
| n8ao | 2.1.0 | ISC |
| gsap | 3.15.1 | GSAP Standard License (gratuita) |
| zustand | 5.1.0 | MIT |
| meshoptimizer | 1.3.0 | MIT |
| react / react-dom | 19.3.1 | MIT |

Repository studiati come riferimento (non copiati): ahujasid/blender-mcp (GPL-3), StarKnightt/tiny-planet (MIT), pmndrs/ecctrl (MIT), pmndrs/react-three-fiber (MIT).
Skill Blender: arjun988/blender-skills e EL4CTEO/blender-skills (MIT), licenze in `../.claude/skills-licenze/`.
