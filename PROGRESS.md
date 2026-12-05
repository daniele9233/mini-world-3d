# OUR LITTLE WORLD — stato al 1/12/2026 (interrotto per limite di utilizzo)

## Fatto e verificato
- **Ambiente**: Blender 5.3 (`D:\programms\Blender`), Node 24, RTX 4080 SUPER. Dipendenze npm installate con lockfile (`package-lock.json`).
- **Blender MCP**: addon aggiornato (protocollo 17), telemetria spenta, prova reale riuscita: oggetto, bevel, materiale, trasformazioni, `blender/scenes/mcp_test.blend`, render OptiX 0,8 s.
- **Skill Blender** (arjun988, EL4CTEO): gia' installate e riconosciute in `.claude/skills`.
- **Repository studiati** in `references/`: blender-mcp, ecctrl 2.0.2 (gravita' personalizzata: si'), tiny-planet (MIT), react-three-fiber. Messenger analizzato con browser vero: `docs/REFERENCE_ANALYSIS.md`.
- **Concept** (FLUX locale): `assets/references/concept/` (tavola.jpg). Obiettivo: `2_piazza_s9`, `6_terza_persona_s9`, `7_notte_s9`.
- **Texture CC0** Poly Haven: `assets/textures/src` -> `tools/build_textures.py` -> `assets/textures/web` (copiate in `public/textures`).
- **Toolkit Blender** `blender/scripts/olw/`: `core` (geometria numpy), `mats`, `view`, `arch` + `town` (edifici), `ground` (selciato in pietre vere), `piazza` (10 edifici + seconda fila + chiesetta + campanile + 4 strade), `bake` (Cycles per vertice: cielo, alone, rimbalzo del sole, lampade), `export` (GLB propri).
- **Comando unico**: `blender -b --factory-startup --python-exit-code 1 -P blender/scripts/build_piazza.py -- draft noprops` (circa 40 s) -> `public/world/*`.
- **Resa nel browser** (React Three Fiber): `src/world/*`, `src/shaders/olw.ts`, pagina di prova `look/`. Immagini vere: `renders/web/` (comando `node tools/look.mjs renders/web hero b wall`). 170-270 fps a 1600x900 (senza arredo, vegetazione, personaggio).

## Interrotto a meta' (subagenti fermati; i file su disco sono parziali e NON verificati)
- `blender/scripts/olw/plants*.py` vegetazione · `blender/scripts/olw/props*.py` arredo · `blender/characters/` animazioni avatar · motore in `src/` (store, physics, characters, camera, ui, audio...) e `tests/`.
- I quattro incarichi completi sono descritti in `docs/CONVENTIONS.md` e qui sotto.

## Da fare per chiudere la piazza (vertical slice), in ordine
1. Finire/verificare vegetazione, arredo (fontana!), clip dell'avatar, motore R3F + Rapier + Ecctrl.
2. `blender/scripts/olw/dress.py` con `run(sk, plants=True)`: mette arredo e piante usando `sk.anchors` (balconi, davanzali, porte, botteghe) e aggiunge `sk.lights`, `sk.col`, `sk.streams`. `build_piazza.py` lo carica gia' se esiste.
3. Integrare `WorldVisual` + `PostChain` nel motore (sostituire i segnaposto `src/world/World.tsx`, `PostFX.tsx`); luce dell'avatar dalle sonde `public/world/probes.bin`.
4. Cottura piena: `build_piazza.py -- full`; compressione meshopt (GLB statico ora 100 MB) e texture KTX2.
5. Terreno del pianeta, mare, acqua, raggi di luce, notte/ora blu da regolare (parametri gia' in `src/world/atmosphere.ts`, mai guardati).
6. Test Playwright, benchmark, video, controllo visivo indipendente, voto motivato. Poi ok di Daniele prima di espandere alle aree B-F.

## Difetti gia' visti
- Macchia nera sotto la finestra a sinistra del portone di B4: vertici del muro nascosti da zoccolo/davanzale cotti a zero (riempire i vertici occlusi dai vicini in `build_piazza.py` dopo `smooth`).
- Timpano della chiesetta: tegole che bucano il muro e cornice inclinata staccata (`piazza.chapel`).
- Righe di legno ancora visibili su alcuni infissi; colore sole/ombra da avvicinare ai concept; nuvole deboli.
- Qualche sasso mancante accanto alle fasce radiali (previsto: erba e terra nei giunti).


## Corralejo (3/12/2026)
- **P0** (posizione, blockout, sole per area) approvata e salvata in `blender/scenes/versions/corralejo_p0/`.
- **P3, campione del lungomare**: fatto, aspetta il via di Daniele. Foto nel gioco vero in `renders/corralejo/p3/gioco/` (giorno e ora blu), confronti coi riferimenti in `renders/corralejo/p3/confronto_riferimenti/`, prova che la piazza è identica in `renders/corralejo/p3/confronto_piazza/` (cambiano solo le foglie al vento, come tra due foto della stessa versione).
- Restano visibili intorno i blocchi grigi e le gru segnaposto di P0.
