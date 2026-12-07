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


## Corralejo (6/12/2026)
- **P0** (posizione, blockout, sole per area) approvata e salvata in `blender/scenes/versions/corralejo_p0/`.
- **P3** (campione 17 m del lungomare Fogalera) approvata e salvata in `blender/scenes/versions/corralejo_p3/` (integrata in P4).
- **P1** (campione dune + FV-104 + anello 5×5 m + flora canaria, 1.26 MiB) approvata il 6/12/2026 e salvata in `blender/scenes/versions/corralejo_p1/`.
- **P4** (tutta Av. Marítima ~105 m: Porto Vecchio + 2 gru, El Pescador, Fogalera, lettere 3D CORRALEJO, La Lonja, catamarano, Mirador Lobos, Casa del Mare, 6 palme, 14.37 MiB) approvata il 6/12/2026 e salvata in `blender/scenes/versions/corralejo_p4/`.
- **Gameplay & UX (5/12/2026)**: movimento e auto-follow camera stile `messenger.abeto.co`, 3 distanze visuali (`V`: Standard / Lontana / Ampia), selettore 3D in-gioco (`X`, dev only). Repository pushato su GitHub (`daniele9233/mini-world-3d`).
- **Decisione esplicita di Daniele (6/12/2026)**: **niente Isla de Lobos e niente Lanzarote** (rimosse dal terreno del pianeta).
- **P2** (dune complete di Corralejo, strada FV-104 completa, 4 anelli paravento vulcanici, coni vulcanici ovest, flora canaria istanziata, 3.83 MB) approvata il 6/12/2026 e salvata in `blender/scenes/versions/corralejo_p2/`.
- **P5** (Tapas Oscar Calle Iglesia 17, 13 Bistrot & Tapas Bar, Casa Canaria col balcone a 3 archi, retro La Lonja, vicolo pedonale Calle Iglesia, 5.80 MB) approvata il 6/12/2026 e salvata in `blender/scenes/versions/corralejo_p5/`.
- **P6** (Av. Ntra. Sra. del Carmen, rotonda, Torre dell'Orologio, pizzeria d'angolo, galleria negozi NEED MONEY FOR SHOES / ALE-HOP / EDELWEISS, 4 ficus potati, scultura ad anello, 5 paletti neri, cartelli stradali, rastrelliera bici, 7 lampioni ad arco doppio, Paseo Sur, 5.11 MB) approvata il 6/12/2026 e salvata in `blender/scenes/versions/corralejo_p6/`.
- **Prossima porzione in corso**: **P7** (Calle Geranio con casa loro `N 2` + integrazione finale di sedute, ricordi segnaposto, scritte zona, audio e percorso completo).
