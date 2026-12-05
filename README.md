# Our Little World

Un borgo mediterraneo su un piccolo pianeta (raggio 90 m), esplorabile nel browser in terza persona, con gravità sferica.
Prima parte consegnata: **la piazza** (vertical slice) con il resto del pianeta (colline, campi, strade bianche, mare) a dettaglio minore.

## Avvio
```
npm install
npm run dev        # http://127.0.0.1:5210
npm run build      # build di produzione in dist/
npm run test       # test Playwright (serve una GPU vera: Chrome, D3D11)
npm run test:unit  # test vitest (matematica del pianeta, controller)
```
Parametri utili nell'indirizzo: `?auto=1` (salta il titolo), `?time=0|1|2` (tramonto, ora blu, notte), `?q=cinematic|high|balanced`, `?hud=0`, `?tex=jpg`.

## Comandi di gioco
WASD o frecce per camminare, Shift corri, Spazio salta, E interagisci (ricordi, sedute), mouse trascinato per guardare, rotellina zoom,
C cambia inquadratura, Esc pausa, M audio, 1-4 gesti (saluto, gioia, sedersi, guardarsi intorno), F3 statistiche.

## Rigenerare il mondo (Blender 5.3, tutto in locale e gratis)
```
blender -b --factory-startup --python-exit-code 1 -P blender/scripts/build_piazza.py -- full save   # costruisce, cuoce la luce, esporta (~4 min)
node tools/compress.mjs public/world                                                                 # meshopt
node tools/ktx2.mjs                                                                                  # texture KTX2
```
`draft` invece di `full` cuoce più in fretta (meno campioni). Le texture sorgenti si rigenerano con `python tools/build_textures.py`.

## Struttura
- `blender/scripts/olw/` generatori: `core` (geometria numpy), `arch` + `town` (edifici), `piazza` (pianta della piazza), `ground` (selciato),
  `planet` (terreno e mare), `plants*` (vegetazione), `props*` (arredo), `dress*` (allestimento), `bake` (luce Cycles per vertice), `export` (GLB).
- `src/world/` resa (materiali, cielo, atmosfere, post-produzione), `src/shaders/` GLSL; `src/physics`, `src/characters`, `src/camera`, `src/story`,
  `src/ui`, `src/audio`, `src/store` gioco.
- `public/world/` mondo esportato, `public/models/gioia.glb` avatar con 16 animazioni, `public/story/memories.json` ricordi (testi da scrivere).
- Documenti: `ART_DIRECTION.md`, `ASSET_MANIFEST.md`, `PROGRESS.md`, `QUALITY_REPORT.md`, `PERFORMANCE_REPORT.md`, `docs/`.

## I ricordi
`public/story/memories.json`: titolo, testo, data, immagini (in `public/story/media/`, restano sul PC). I testi attuali sono segnaposto da sostituire:
nessun fatto della vostra storia è stato inventato.
