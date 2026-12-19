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

## Come viaggiano i file pesanti
Gli originali in `public/` non si toccano: li impacchetta da solo il plugin `tools/leggero.ts` (in sviluppo al volo, con copia in
`node_modules/.cache/olw`; nella build dentro `dist/`), quindi dopo aver rigenerato il mondo non c'è niente in più da lanciare.
- Modelli e mondo (`.glb`, `.bin`): `<file>z`, lo stesso file in gzip, identico byte per byte una volta aperto.
- Texture (`.ktx2`): divise in `<file>a` (tutto tranne il livello a piena misura, circa un quarto del peso) e `<file>b`. Prima si mostra la
  versione a metà misura, poi in sottofondo arriva il resto e la texture torna l'originale (`src/world/pacchetti.ts`, `materials.ts`).
- Prima arrivano la piazza e le strade; Corralejo e i luoghi di Roma arrivano dopo, in sottofondo (`src/world/zone.ts`). Una zona nuova in
  `planet.json` va aggiunta in `ORDINE` e `LUOGHI` di `zone.ts`, altrimenti si scarica subito insieme alla piazza.
- `window.__olw.ready`: la piazza è pronta. `window.__olw.complete`: è arrivato tutto il mondo (lo aspettano gli strumenti per le foto).
- `public/avatar_prove/` non finisce mai in `dist/`.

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
