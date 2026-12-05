# OUR LITTLE WORLD — NUOVA AREA: CORRALEJO (dune + paese)

Master prompt del 3/12/2026, scritto con Daniele. Rispondi sempre in italiano.
Lavori in autonomia **dentro una porzione**, ma ti fermi alla fine di ogni porzione (vedi §4).

---

## 0. Prima di tutto: leggi (non partire da zero)

Progetto: `D:\3dGioia\storyboard\our-little-world\`

1. `D:\3dGioia\storyboard\CLAUDE.md`, sezione «Our Little World».
2. Le memorie: our-little-world-stile-approvato, our-little-world-metodo, esempio-prima-del-lavoro, corralejo-decisioni.
3. In `our-little-world/`: README.md, ART_DIRECTION.md, docs/CONVENTIONS.md, PROJECT_PLAN.md, PROGRESS.md, ASSET_MANIFEST.md.
4. Il generatore della piazza:
   - `blender/scripts/build_piazza.py`;
   - il toolkit `blender/scripts/olw/` (core, arch, town, ground, planet, dress, dress_props, bake, export, plants\*, props\*).
5. La resa web:
   - `src/world/` (atmosphere, materials, piazza, streams, sky, WorldVisual, PostChain);
   - `src/shaders/olw.ts`;
   - `blender/materials/materials.json`.
6. Il motore: `src/physics`, `src/camera`, `src/story`, `src/components/WorldBridge.tsx`.
7. Gli strumenti: `tools/look.mjs`, `tools/cams.json`, `tools/shots.mjs`, `tools/compress.mjs`, `tools/ktx2.mjs`.
8. I riferimenti: `D:\3dGioia\storyboard\riferimenti\luoghi\corralejo\` (LEGGIMI.txt + 10 immagini). Guardale tutte.

---

## 1. Cose intoccabili

- **La piazza è approvata** (3/12, «è superbo»): stile, resa, pipeline, struttura del codice. Non cambiarne l'aspetto né la pipeline senza chiedere.
  - Le modifiche ai moduli condivisi (core.py, bake.py, export.py, planet.py, materials.ts, olw.ts, atmosphere.ts, piazza.ts…) devono essere retrocompatibili.
  - All'inizio fai le foto di riferimento della piazza con `look.mjs` e `shots.mjs`. A ogni porzione rifalle e dimostra che la piazza è identica.
- **Gioia** (`public/models/gioia.glb`) è approvata: non cambiarla. Se pensi che servano abiti da spiaggia, chiedi prima.
- Non toccare `mondo/v05_mondo_di_gioia_APPROVATO/`.
- **Non inventare fatti della loro storia.**
  - Il testo dei ricordi resta un segnaposto finché Daniele non lo scrive.
  - Date, abitudini, chi ha fatto cosa: chiedi.
- **Niente servizi a pagamento**: niente crediti, niente generate_3d a pagamento, niente GPU a noleggio. Tutto in locale e gratis.
- **Asset**: solo CC0. Font solo con licenza libera (OFL ecc.). Annota tutto in ASSET_MANIFEST.md.
- **Non fare, salvo richiesta**: benchmark completo, video di gioco, QUALITY/PERFORMANCE REPORT, luce di Gioia dalle sonde, le aree future (§2.3).

---

## 2. Cosa costruire

### 2.1 La loro Corralejo (fatti detti da Daniele)

- **Vivono in Calle Geranio.**
- Il loro percorso: da casa scendono per **Av. Ntra. Sra. del Carmen** (i negozietti), poi vanno su **Av. Marítima** (la spiaggetta e i ristoranti sul lungomare).
- **Tappa fissa: Tapas Oscar**, Calle Iglesia 17: ci vanno spesso.
- Vanno spesso alle **dune di Corralejo**. Lì ci sono **anelli di sassi impilati di circa 5 × 5 m** che riparano dal vento.
- **Il paesaggio deve essere SUPER riconoscibile.**
  - **Le insegne vere dei negozi restano** (decisione di Daniele: eccezione alla regola generale «niente insegne» di CLAUDE.md). Questo vale anche per «TAPAS OSCAR», le scritte sulle tende e le lettere «CORRALEJO» sul muretto della spiaggetta.
  - Le scritte si disegnano in locale come texture (Pillow, font liberi simili all'originale).
  - Unica eccezione: i cartelloni pubblicitari con foto di persone reali diventano manifesti generici. Il nome del negozio resta.

### 2.2 Le 5 parti, nell'ordine del loro percorso

Come per la piazza: compressa e riconoscibile, non in scala. I chilometri veri diventano pochi passi.

> Calle Geranio (casa) → Av. Ntra. Sra. del Carmen (negozi, rotonda) → Calle Iglesia (Tapas Oscar) → Av. Marítima (lungomare, spiaggetta del porto vecchio) → strada tra le dune → Dune e spiaggia

#### A) Dune di Corralejo (immagini 05, 06, 07)

- Sabbia chiarissima color crema, quasi bianca. Creste morbide; versanti sottovento più ripidi.
- Increspature del vento perpendicolari agli alisei da nord-nordest.
- Cespugli grigio-verdi (balancón), ciascuno sulla sua montagnetta di sabbia, con la scia sottovento. Qualche uvilla de mar, ciuffi d'erba, aulaga.
- **Anelli di sassi vulcanici scuri impilati a secco, circa 5 × 5 m, alti circa 1 m**, con un'apertura sottovento. Ce ne sono più di uno: uno è il «loro» punto di sosta.
- **Strada nera tra le dune** con i paletti di legno sul bordo (05): è anche l'ingresso dell'area dal resto del pianeta.
- Riva: mare turchese sulle secche, blu profondo al largo, scogli e lingue di roccia nera, onde bianche lente, sabbia bagnata più scura.
- Sfondo:
  - montagne vulcaniche bruno-rosse nell'entroterra;
  - **Isla de Lobos** (cono bruno-rossiccio) come isolotto nel mare del pianeta;
  - **Lanzarote** come sagoma sull'orizzonte;
  - il paese bianco in lontananza.
- Opzionali: sabbia che vola dalle creste, impronte di Gioia.

#### B) Av. Marítima e la spiaggetta del porto vecchio (immagini 03, 04, 10)

- Spiaggetta dorata; acqua bassa trasparente turchese con macchie scure di alghe; banco di roccia vulcanica nera.
- Lungomare in lastre grigie. Ringhiere con pilastrini bianchi e corrimano blu; scalinate e rampa blu verso la spiaggia; il muretto con le lettere «CORRALEJO».
- Case bianche a 2–4 piani con infissi e bordi blu, tetti piatti con terrazze.
- Ristoranti con vetrate, pergole e tavolini, con le loro insegne.
- Palme, lampioni blu alti, barche e catamarani tirati a riva, il porto con le gru sullo sfondo.

#### C) Tapas Oscar, Calle Iglesia 17 (immagini 08, 09) — massimo dettaglio

- Facciata crema/ocra. Insegna «TAPAS OSCAR» in lettere di metallo scuro tra due ruote di carro.
- Tende color crema con «COCINA · TAPAS · OSCAR» e la sagoma del prosciutto.
- Interno con muro di pietra a vista e porte di legno scuro.
- Arredo:
  - tavoli di legno con tovaglie gialle e sedie di legno curvato;
  - botti come tavolini alti;
  - pali argentati con vasi di fiori rosa;
  - lampadine appese;
  - terrazzo sopra con ringhiere di legno scuro a X.
- Accanto: casa bianca con balcone canario di legno ad archi, e il locale vicino con la sua insegna.
- Il momento giusto è **l'ora blu con le luci accese** (08).

#### D) Av. Ntra. Sra. del Carmen (immagini 01, 02)

- Marciapiedi in mattonelle rosate, carreggiata grigia, paletti neri, rotonda con aiuola.
- Palazzine bianche o crema a 3–4 piani con balconi. Piano terra di negozietti con vetrine, tende e **le loro insegne vere**.
- Lampioni grigi ad arco doppio, alberi a chioma tonda potata, torre dell'orologio con tetto a piramide.
- Cartelli stradali, rastrelliere con bici, la scultura ad anello.

#### E) Calle Geranio (casa)

- Nessuna immagine: guardala su Street View, cercando **solo il nome della via**. Mai il loro nome o altri dati personali nelle ricerche.
- **Chiedi a Daniele quale edificio è casa loro** prima di farlo.

**Atmosfere** (le 3 che esistono già):
- dune al tramonto dorato;
- Tapas Oscar e lungomare all'ora blu con le luci;
- tutto anche di notte.

**Audio**: vento e onde alle dune, risacca e voci lontane sul lungomare, con il sistema audio sintetizzato esistente.

### 2.3 Il pianeta resta piccolo: lascia spazio alle aree future

- **R resta 90 m. Il mini mondo non deve diventare gigantesco.**
- Più avanti Daniele vuole aggiungere:
  - il **centro commerciale**;
  - la **pizzeria dove si sono innamorati**;
  - **altre 2 scene**.
- Non costruirle, ma riserva lo spazio: 4 posti da circa 40 × 40 m, raggiungibili a piedi, con il mare in mezzo dove serve.
- Indicazione di misura: tutta Corralejo in circa **100 × 70 m utili** (dune circa 50 × 40, paese circa 60 × 50), sfondi esclusi.
- Scrivi `docs/PLANET_LAYOUT.md` con la mappa di tutto il pianeta:
  - piazza (esistente, al polo nord);
  - Corralejo e le sue 5 parti;
  - i 4 posti riservati;
  - strade e sentieri tra le aree;
  - mare.

---

## 3. Problemi tecnici (decidi, poi documenta in PLANET_LAYOUT.md / CORRALEJO_ART.md)

**a) Posizione.**
- Leggi planet.py: calotte c0–c3, SEA = -1.6, ROADS, height(); l'altopiano del borgo arriva a circa 58 m d'arco dal polo.
- Corralejo va su una calotta con costa vera. Il mare deve toccare sia le dune sia il lungomare.

**b) Sole per area** (problema noto).
- Oggi il sole è fisso nello spazio del pianeta: lontano dalla piazza è sotto l'orizzonte.
- Ogni area ha il suo sole, definito nel proprio riferimento locale.
- Nel browser la direzione si interpola secondo la posizione di Gioia; ombre, cielo, atmosfera e nebbia la seguono, senza salti.
- La cottura di ogni area usa il proprio sole. La piazza resta identica.

**c) Pipeline.**
- Generatore `blender/scripts/build_corralejo.py` che riusa core, bake, export, planet e dress. Si modella piatto, poi `bend`.
- Cottura per vertice nei 4 termini, sonde proprie, cache npz, modalità bozza e piena.
- Output separati: `corralejo*.glb`, la parte trasparente, le istanze, `corralejo.json`, collider.
- `loadArea('corralejo')` con caricamento a distanza.
- Le case canarie (tetti piatti, calce, niente coppi, bordi colorati) sono una **variante** di town.py e arch.py: aggiungi codice senza cambiare il comportamento della piazza.

**d) Materiali nuovi.**
- **sand**: triplanare, increspature orientate col vento, riflessi minuscoli discreti, sabbia bagnata e schiuma alla riva.
- Mare turchese sulle secche (l'alfa del mare porta già la profondità).
- Lastre grigie del lungomare, mattonelle rosate, roccia vulcanica nera.
- **Insegne**: atlante di texture con le scritte.
- Texture CC0 rielaborate con `tools/build_textures.py`.

**e) Misure.**
- Peso: tutta Corralejo **≤ 35 MB compressi**.
- 144 fps a 1600×900 sulla RTX 4080 SUPER, sia in piazza sia a Corralejo.

---

## 4. LAVORO A PORZIONI — REGOLA PIÙ IMPORTANTE

Daniele: «ho paura che inizi questo lavoro e non mi piace; quando hai creato una porzione di scena mostramela e ti dico se proseguire».

Quindi:
- Lavora **una porzione alla volta**.
- Alla fine di ogni porzione:
  - immagini dal **motore vero** (pagina look/ o gioco), da camere fisse, nelle atmosfere giuste, con Gioia in scena per la scala;
  - confronto con le immagini di riferimento, affiancate;
  - una riga su cosa c'è e cosa manca;
  - la domanda «Proseguo con la porzione N+1?»;
  - poi **FERMATI**.
- Non iniziare la porzione successiva senza un sì esplicito.
- Se chiede modifiche, rifai la stessa porzione.
- Salva ogni porzione approvata a parte (sorgenti + GLB in `blender/scenes/versions/corralejo_pN/`), così si può tornare indietro.

| # | Porzione | Cosa mostri |
| --- | --- | --- |
| P0 | Mappa del pianeta in blocchi grigi nel motore vero: piazza, le 5 parti di Corralejo, i 4 posti riservati, strade, mare | vista dall'alto + 2 viste a terra + PLANET_LAYOUT.md |
| P1 | Esempio dune: una duna di circa 30×30 m col materiale sabbia, **un anello di sassi da 5 m**, 3–4 cespugli sulle loro montagnette, un tratto di riva | 3 atmosfere, da vicino e da lontano |
| P2 | Dune complete + strada con i paletti + Lobos, Lanzarote, montagne | come sopra + confronto con 05, 06, 07 |
| P3 | Esempio lungomare: circa 15 m di Av. Marítima con spiaggetta, scalinata, ringhiera bianca e blu, una casa con infissi blu, una barca, un'insegna | giorno + ora blu, confronto con 03, 04, 10 |
| P4 | Av. Marítima completa + spiaggetta del porto vecchio con le lettere CORRALEJO | confronto con 03, 04, 10 |
| P5 | Tapas Oscar e Calle Iglesia (massimo dettaglio) | ora blu con le luci accese, confronto con 08, 09 |
| P6 | Av. Ntra. Sra. del Carmen con negozi e insegne, rotonda, torre dell'orologio | confronto con 01, 02 |
| P7 | Calle Geranio (dopo aver chiesto quale casa) + collegamenti + integrazione | percorso a piedi casa → negozi → Tapas Oscar → spiaggetta → dune |

Integrazione (P7):
- collider;
- punti di sosta e sedute: l'anello di sassi, la cresta più alta, la scalinata della spiaggetta, un tavolo di Tapas Oscar;
- ancore dei ricordi con testo segnaposto;
- scritta all'arrivo per ogni parte;
- inquadrature in `tools/shots.json`;
- audio;
- passaggio dalla piazza: a piedi sul pianeta e con il volo esistente.

---

## 5. Ricerca sui luoghi (autorizzata da Daniele)

- Puoi usare Google Maps, Street View, Google Earth, Google Immagini, Instagram e siti pubblici, col browser integrato, per avere più dettagli: facciate, colori, insegne, pavimenti, lampioni, piante, la forma delle dune.
- Salva le schermate in `riferimenti/luoghi/corralejo/ricerca/` con un LEGGIMI (posto, fonte, data).
- Servono solo da guardare: mai come texture e mai pubblicate.
- Non fare accessi con account. Se un sito chiede di accedere, lascialo stare o chiedi a Daniele.
- Video e foto di Daniele in `F:\Fuerteventura\`:
  - quello indicato è `DJI_20240721214530_0006_D.MP4` (drone, 3,7 GB; dal nome 21/7/2024 alle 21:45, da confermare con lui);
  - ci sono altri 12 video DJI del 21–23/7/2024, più `foto-akaso` (176 file) e `video-akaso` (38).
- Per i video: estrai pochi fotogrammi a bassa risoluzione con FFmpeg in `riferimenti/foto/corralejo/` (cartella privata).
- Non copiare i video e non spostare niente.
- Usali solo per i luoghi e la luce. Se ci sono persone, guardale solo per il luogo. Non dedurne fatti della storia senza chiedere.
- Le foto e i video personali non escono dal PC e non vanno a servizi esterni.

---

## 6. Organizzazione (come per la piazza)

- **Tu sei il capo**: architettura, mappa del pianeta, terreno e dune, sabbia e mare, luce e cottura, export, resa, integrazione.
- **Subagenti in parallelo** solo quando servono, su file separati, con brief completi:
  - vegetazione delle dune: `olw/plants_dune*.py`;
  - anelli di sassi, rocce, barche, ringhiere, arredo del lungomare e di Tapas Oscar: `olw/props_canarie*.py`;
  - insegne e atlante delle scritte: `olw/signs*.py` + `tools/`;
  - se serve, motore: caricamento aree, sole per area, audio.
- Ogni subagente guarda i propri render e consegna API e misure. Tu verifichi le tavole prima di usarle.
- Se un subagente si ferma per il limite di utilizzo, riprendilo con SendMessage.
- Blender: `D:\programms\Blender\blender.exe -b --factory-startup --python-exit-code 1 -P <script>`. Skill Blender e three.js in `.claude/skills/`.
- Gioco: `our-little-world/Avvia il gioco.bat`, oppure preview_start «our-little-world» (porta 5210). Pagina look/ sulla porta 5215.

## 7. Trappole già incontrate

- La shell di Windows tronca i comandi oltre circa 8000 caratteri: scrivi i file lunghi col tool Write.
- `Geo.F` usa offset globali: per i template usa `Geo.facing`. I poligoni del suolo vanno in senso antiorario (CCW), altrimenti escono neri.
- I vertici coperti si cuociono neri: riempili dai vicini, come in build_piazza.py.
- gltf-transform: usa `compress.mjs` così com'è (prune con keepAttributes, quantizzazione solo di POSITION e NORMAL). Salta `*_inst.glb` e `colliders.glb`.
- KTX2: precarica in loadArea. Non sono capovolte: c'è il define `OLW_FLIPV`.
- CubeCamera: `coordinateSystem` va preso dal renderer.
- Le istanze vogliono `applyMatrix4(matrixWorld)`.
- Mai una cottura Blender insieme a misure di fps: la GPU è la stessa.
- Il server di preview_start si spegne a fine turno. Vite vuole `CI=true` e c'è un solo server per progetto.

## 8. Alla fine di ogni porzione approvata

Aggiorna PROGRESS.md e PROJECT_PLAN.md. Se cambia qualcosa di stabile, aggiorna anche README.md, ASSET_MANIFEST.md, CLAUDE.md e le memorie.

**INIZIA DALLA LETTURA (§0), POI LA PORZIONE P0. FERMATI DOPO P0.**
