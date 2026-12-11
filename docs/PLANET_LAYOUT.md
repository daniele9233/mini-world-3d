# La mappa del pianeta (porzione P0 di Corralejo, 3/12/2026)

Il pianeta resta piccolo: raggio **90 m**, mare a **−1,6 m** sotto il livello della piazza.
La piazza approvata sta al polo nord. Attorno a lei, fino a **60 m d'arco**, non cambia niente: forma del terreno, colori, luce cotta e alberi sono quelli approvati (verifiche in fondo).

![Il pianeta visto dal polo](img/planet_layout.png)

![Corralejo nel suo riferimento](img/corralejo_layout.png)

Le due mappe si rifanno con `python tools/planet_map.py`. Lo stesso comando controlla anche che entro 60 m dal polo l'altezza non sia cambiata e stampa l'altezza del sole in ogni area.

## Coordinate

- **Carta del polo** (quella di `cams.json`, del teletrasporto di sviluppo e di `setCameraPose`): metri d'arco, x verso est, y verso nord, centro sulla fontana. È una proiezione azimutale equidistante e vale su tutto il pianeta: 141 m è l'equatore, 283 m il polo opposto.
- **Riferimento di un'area** (`olw/planet_layout.py`, classe `Frame`): ogni area si disegna piatta nei suoi metri (x est, y nord *veri*, z in alto, 0 = livello della piazza). Poi si piega sul pianeta attorno al proprio centro e si porta al suo posto lungo il cerchio massimo, come fa `bend_frame`. `Frame.chart()` converte i punti locali nella carta del polo: le camere e i teletrasporti si calcolano così, senza conti a mano.

## Le aree

| Area | Centro (carta del polo) | Distanza dal polo | Rotazione | Misure utili |
| --- | --- | --- | --- | --- |
| Piazza (esistente) | 0, 0 | 0 | 0° | altopiano del borgo fino a circa 58 m |
| **Corralejo** | 36,2, −135,2 (azimut −75°) | 140 m, sull'equatore | −165° | isola 105 × 124 m; paese 86 × 53, dune 69 × 58 |
| Posto riservato 1 | −9,8, 111,6 | 112 m | 5° | 40 × 40 m |
| Posto riservato 2 | −97,0, 56,0 | 112 m | 60° | 40 × 40 m |
| Posto riservato 3 | −105,2, −38,3 | 112 m | 110° | 40 × 40 m |
| Posto riservato 4 | 97,0, 56,0 | 112 m | −60° | 40 × 40 m |

I quattro posti riservati sono per il **centro commerciale**, la **pizzeria dove vi siete innamorati** e le **altre 2 scene**. Quale va dove si decide quando arrivano. Ognuno è un quadrato a filo della piazza con gli angoli arrotondati e un bordo di 7 m per camminarci intorno. Nel blockout è una lastra grigia con quattro paletti agli angoli.

### Corralejo e le sue 5 parti

Corralejo è un'isola collegata alla terra della piazza da un istmo di sabbia, in fondo alla strada bianca del sud. È orientata col **nord vero**: si arriva da sud, si attraversano le dune e si entra in paese. Il mare è a nord e a est, Lobos a est, Lanzarote a nord-est (come sagoma) e le colline vulcaniche a ovest.

| | Parte | Dove (metri locali) | Cosa c'è nel blockout |
| --- | --- | --- | --- |
| A | **Dune** | x −30…42, y −57…−4 (3 400 m²) | strada nera tra le dune (73 m, 7 m di larghezza) con paletti ogni 4 m, dune trasversali al vento (da NNE), 4 anelli di sassi da circa 5 × 5 m con l'apertura a sottovento; quello rosso scuro è il vostro |
| B | **Av. Marítima** | lungo la costa nord ed est | lungomare largo 6 m con ringhiera lato mare, spiaggetta del porto vecchio davanti al fronte nord (centro x −17,5, y 56; muro del lungomare a y 52,4), porto con molo e due gru a nord-ovest. **Fatti per davvero in P3: x −26,5…−9,6** (vedi sotto) |
| C | **Calle Iglesia / Tapas Oscar** | x −1…24, y 27…47 | via est-ovest a y 36; Tapas Oscar (blocco color sabbia, 9 × 6,6 m) all'angolo col lungomare, con la terrazza sulla via |
| D | **Av. Ntra. Sra. del Carmen** | x −20…2, y 0…47 | viale nord-sud a x −6, rotonda col torrino dell'orologio all'ingresso del paese (x −6, y 7,5), poi la via verso il lungomare |
| E | **Calle Geranio** | x −46…−20, y 11…29 | via est-ovest a y 20 che parte da Av. del Carmen. **Quale edificio è casa vostra lo chiedo a Daniele prima di farlo**: nel blockout sono tutti volumi generici |

Volumi del paese: case lungo le vie (fronte 6,5–10 m, 2–4 piani da 3,1 m) e riempimento del resto dell'altopiano. Sono **solo segnaposto** per le misure, non edifici veri.

**Misure rispetto all'indicazione del master prompt** (paese circa 60 × 50, dune circa 50 × 40, tutto circa 100 × 70): il paese è 86 × 53 e le dune 69 × 58, quindi circa il 30–40 % in più per lato. Le dune stanno *a sud* del paese, come nella realtà, invece che accanto: per questo l'isola è più lunga da nord a sud. Se Daniele la preferisce più piccola, si stringe cambiando le costanti `C_*` in `planet_layout.py` (il blockout e la cottura si rifanno da soli).

## Strade e sentieri

- Le **5 strade bianche** della piazza partono come prima: i primi punti sono identici, quindi dentro 60 m non cambia niente. Poi proseguono fino a un posto riservato o a Corralejo: nord → riservato 1, sud → Corralejo (40 m fino all'inizio della strada tra le dune), ovest → riservato 2, ramo ovest-sud → riservato 3, est → riservato 4.
- Dove una strada passa sul mare, il terreno fa un **ponte di terra** largo circa 6 m (`height()`, solo oltre 60 m), così tutto si raggiunge a piedi.
- A Corralejo le vie sono nastri grigi appoggiati al terreno, la strada delle dune è nera.

## Mare

- Livello −1,6 m. In P0 `sea.glb` non era cambiato; **in P3 è stato rigenerato** (`build_planet.py`) per la spiaggetta e per chiudere i buchi del mare che facevano vedere spiagge bianche.
- Terra: rispetto a planet_v1 restano la calotta del borgo (c0) e quella lontana di sud-ovest (c3). Tolte la calotta est, dove ora c'è Corralejo da sola, e quella sul lato opposto, che chiudeva il mare a nord di Corralejo.
- Corralejo ha spiagge vere: sabbia che entra in acqua e una secca turchese larga circa 30 m. Il mare tocca sia le dune (ovest, est) sia il lungomare (nord, est). Lobos è un isolotto vulcanico con cratere. Lanzarote è una lingua di terra bassa all'orizzonte, a nord-est.
- **Nota**: su un pianeta di 90 m, dalle dune Lanzarote è oltre l'orizzonte della curvatura. Per vederla da lì come nella realtà serve una **sagoma nel cielo**, che va fatta in P2 (sfondi).

## §3a Posizione: la decisione

Corralejo sta a **140 m d'arco dal polo**, sull'equatore, all'azimut −75° (sud-est), alla fine della strada bianca del sud. I motivi:

1. Deve stare su una calotta sua con costa vera e mare su due lati. Vicino alla piazza non c'è posto: il borgo arriva a 58 m e oltre ci sono le colline approvate.
2. A 140 m la piazza è dietro la curvatura. Da Corralejo non si vede la Toscana e dalla piazza non si vede Corralejo: due mondi separati, uniti da una passeggiata (istmo e dune).
3. Restano liberi i quattro posti a 112 m, distribuiti attorno al borgo (nord, ovest, sud-ovest, est), ognuno alla fine di una delle strade che esistevano già.
4. Il nord vero di Corralejo è rivolto lontano dalla piazza: si arriva dalle dune, come chi arriva in paese dalla FV-104.

## §3b Sole per area: la decisione

Ogni area ha il **suo sole e la sua luna**, scelti nel suo riferimento locale (altezza e azimut veri del posto). Tra un'area e l'altra si fondono con pesi a supporto compatto.

| Ancora | Nucleo / sfumatura | Sole (altezza sull'orizzonte del posto) |
| --- | --- | --- |
| piazza | 40 / 18 m | **identico al sole approvato** (26,9°), stessa luna |
| corralejo_dune (x 10, y −26) | 26 / 34 m | 13°, azimut 258° (luce radente da ovest-sud-ovest: dune lunghe d'ombra) |
| corralejo_paese (x −4, y 30) | 28 / 34 m | 13°, azimut 258° |
| riservato 1–4 | 22 / 34 m | come la piazza, nel proprio riferimento |

- **Pesi** (`planet_layout.weights` in Python, `AreaSuns.weights` nel motore, stessa formula): `w = smoothstep(nucleo + sfumatura → nucleo)` sulla distanza d'arco dal centro dell'ancora, normalizzati. Dentro un nucleo il peso è esattamente 1. Dove nessuna area arriva (mare aperto lontano) decidono le più vicine (inverso della distanza alla quarta).
- **Direzione**: `normalize(Σ w · sole)`, mai sotto **6°** sull'orizzonte locale (alzata mantenendo l'azimut). Lungo le strade la fusione senza alzata scende al massimo a −8° (strada est): l'alzata la tiene sempre sopra.
- **Nel motore** (`src/world/planetLayout.ts`, `WorldVisual.tsx`): il sole e la luna si calcolano a ogni fotogramma nel punto seguito (Gioia nel gioco, il punto inquadrato nella pagina look). Ombre, cielo, alone, nebbia e riflessi li seguono. Il cielo usa già l'alto locale della camera. Quando si è lontani dalla piazza, la mappa dei riflessi del cielo si rifà quando sole o alto cambiano di 2–3°.
- **La piazza resta identica**: quando il peso della piazza è 1 (entro 40 m) il motore usa il sole di `piazza.json` e la luna di sempre, copiati come sono, e la mappa dei riflessi si rifà solo quando cambia l'ora, come prima. Senza `planet.json` il motore si comporta esattamente come prima.
- **Cottura** (`build_planet.py`): il cielo si cuoce una volta sola; alone e rimbalzo del sole si cuociono una volta per ogni ancora, ciascuna col suo sole, e si fondono per vertice con gli stessi pesi. Per il sole della piazza si usa la cottura approvata (`cache/piazza_full.npz`, stessa mesh): **entro 55 m dal polo la luce cotta del terreno è quella approvata, bit per bit**, e sfuma verso la nuova entro 60 m.

## Pipeline e file

| File | Cosa fa |
| --- | --- |
| `blender/scripts/olw/planet_layout.py` | la mappa: aree, riferimenti, poligoni di Corralejo, strade, posti riservati, ancore del sole, pesi |
| `blender/scripts/olw/planet.py` | terreno e mare v2 (stessa API di prima). Entro 60 m è identico a planet_v1 |
| `blender/scripts/olw/planet_v1.py` | copia congelata del pianeta approvato, usata per i controlli. Non va modificata |
| `blender/scripts/olw/blockout_p0.py` | i blocchi grigi di P0 (materiale `BLOCK`, tinta = colore), con le collisioni |
| `blender/scripts/build_planet.py` | costruisce, cuoce ed esporta: `planet.glb`, `p0_layout.glb/.json`, `planet.json`, `colliders.glb`; sistema gli alberi lontani in `piazza_inst.bin` e `piazza.json` |
| `src/world/planetLayout.ts` | soli per area nel motore |
| `tools/planet_map.py` | mappe e controlli |
| `tools/compare_shots.py` | confronto pixel prima/dopo (con il rumore tra due scatti come riferimento) |
| `tools/cams_p0.json`, `tools/shots_p0.json` | camere fisse di P0 (`look.mjs --cams`, `shots.mjs`) |

Comandi:

```
blender -b --factory-startup --python-exit-code 1 -P blender/scripts/build_planet.py -- full     (circa 25 s; draft per le prove)
node tools/compress.mjs public/world
node tools/look.mjs renders/corralejo/p0/viste --cams tools/cams_p0.json --time 0
node tools/shots.mjs tools/shots_p0.json --out renders/corralejo/p0/viste --size 1600x900
```

`build_piazza.py` non va rilanciato per Corralejo. Se un giorno si rifà la piazza, poi va rilanciato `build_planet.py`, che riprende terreno, collisioni e alberi lontani dagli originali approvati in `blender/scenes/versions/piazza_approvata_2026-12-03/`.

Modifiche ai moduli condivisi, tutte compatibili con il comportamento di prima:

- `materials.json`: nuovo materiale `BLOCK`.
- `piazza.ts`: `loadStatic()`, con la logica dei materiali messa in comune.
- `WorldVisual.tsx`: legge `planet.json` se c'è.
- `look/main.tsx`: punto seguito; quarto valore facoltativo `up` delle camere.
- `look.mjs`: `--cams`, e stampa delle risposte HTTP in errore.
- `DevHooks.teleport`: quota `z` facoltativa.

## Verifiche fatte (3/12)

- **Terreno entro 60 m**: mesh, vertici, colori e UV identici a planet_v1. Altezza: differenza massima 0 su 21 421 punti.
- **Luce cotta del terreno entro 55 m**: identica alla cottura approvata.
- **Foto della piazza** (13 camere × 3 atmosfere, `renders/corralejo/p0/piazza_prima` → `piazza_dopo`, mappe delle differenze in `confronto_piazza/`): le differenze sono solo su foglie, fiori e tende mosse dal vento, dello stesso tipo del rumore tra due scatti fatti prima. Nella vista `planet` cambiano solo le terre oltre i 60 m (i posti riservati e Corralejo).
- **Scatti di gioco** (`gioco_prima` → `gioco_dopo`): uguali quelli fermi. Quelli in movimento cambiano solo per i tempi della camminata. La vista d'insieme mostra il nuovo pianeta.
- **Prestazioni**: 144 fps (il limite dello schermo) sia in piazza sia a Corralejo, a 1600 × 900.
- **Peso**: `planet.glb` 3,2 MB compresso (prima 3,3), `p0_layout.glb` 0,2 MB.

## Cose note

- Sopra i 260 m dal centro del pianeta il motore applica tutta la nebbia: è una caratteristica già esistente di `WorldVisual`, non toccata. Le camere aeree stanno a 240–250 m.
- Le spiagge e le dune usano ancora il materiale del terreno della Toscana (erba e terra con tinta calda, e la sabbia chiara di sempre sotto −0,35 m). La sabbia vera, triplanare e con le increspature, arriva con le porzioni successive.


## P3 — il campione del lungomare (3/12)

- Zona `C_P3` / `C_SPIAGGETTA` / `C_BUILT` in `olw/planet_layout.py`: x −26,5…−9,6, dal fronte delle case (y 46,4) al muro del mare (y 52,45). La sabbia sta 0,95 m sotto il lungomare e scende del 10 % fino all'acqua.
- Geometria: `olw/lungomare.py` (pavimento, muro, ringhiera, scalinata, rampa, sabbia, lastre di lava, acqua bassa, casa, arredo) e `olw/props_canarie.py` (ringhiera, lampione alto, barca, sassi, insegna a bandiera, serbatoio). Il tetto piano con parapetto è in `olw/town.py` (`roof type 'flat'`, compatibile con la piazza).
- Comando: `cd blender/scripts && blender -b --factory-startup --python-exit-code 1 -P build_corralejo.py -- full` → `public/world/corralejo_p3.glb` + `corralejo_p3_trans.glb`, voci in `planet.json`, collisori in `colliders.glb`, camere in `tools/shots_p3.json`. Poi `node tools/compress.mjs`.
- Sole: quello dell'ancora `corralejo_paese` (P3 è dentro il suo nucleo).
- Foto: `node tools/shots.mjs tools/shots_p3.json --base http://127.0.0.1:5210 --out renders/corralejo/p3/gioco --size 1600x900`. Il server Vite va riavviato quando nasce un file nuovo in `public/`.

## L'isola più grande a ovest (11/12/2026, notte)

- Decisione di Daniele («isola più grande»): per fare la vietta di casa 5,9 × 31,2 m e il suo parcheggio profondo 15 m (segnalazioni 4 e 5 nel gioco), Corralejo cresce di 16,5 m verso ovest tra C. Anzuelo e C. Palangre. Dune, piazza, Roma e il resto del pianeta non cambiano.
- In `olw/planet_layout.py`: `C_WEST_COAST` (la costa nuova, circa 2 m fuori dal parapetto) e `C_WEST_TOWN` (il piano del paese fino al parapetto: x −76,5, y 3,9 e 45,6) entrano in `C_COAST` e `C_TOWN`; la voce P7 di `C_BUILT` va da x −79; `C_ROADS` segue le vie nuove (Anzuelo y 7,15, Geraneo x −65, Palangre y 42,1, Elcano x −23,1).
- C. Geraneo e il parcheggio stanno 16,5 m più a ovest; C. Palangre e il cantiere 8,65 m più a nord (la fila di case a nord della vietta è profonda 7 m: la palazzina gialla col muro curvo della bozza ne chiede 7,05). Il parapetto sul mare gira intorno alla terra nuova (`hull_stone_p7_muro_costa_s`, `_w`, `_n`).
- Le case della P8 a nord di Palangre si accorciano (vicolo_a, vicolo_b, w4) e il loro vicolo parte dal marciapiede nord di Palangre.
- Dopo `build_planet.py -- full` vanno ricotte tutte le porzioni: `build_corralejo.py -- p2 p4 p5 p6 p7 p8`.
