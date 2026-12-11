# Corralejo, esempio «angolo Ale-Hop, via al mare, Bossa Beach»: piano di lavoro

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Obiettivo:** rendere l'angolo Ale-Hop, la via che scende al mare e il bar Bossa Beach molto più simili al video, nella scala e nella pianta di oggi. È l'esempio da far approvare a Daniele prima delle altre parti.

**Architettura:** si lavora solo nella porzione P6 (`blender/scripts/olw/carmen_p6.py`) e in pezzi nuovi:
- un atlante di insegne nuovo (`olw/signs_carmen.py`, materiale `SIGN_CARMEN`);
- un intonaco bianco liscio (materiale `RENDER`);
- un ficus potato a palla (`clipped_ficus`);
- la mucca Ale-Hop rifatta.

Le funzioni condivise ricevono solo parametri opzionali che, lasciati al valore predefinito, danno il risultato di oggi. Si ricostruisce e si ricuoce solo la P6.

**Strumenti:**
- Python 3 con numpy e Pillow: geometria e insegne.
- Blender 5.3 senza interfaccia: cottura Cycles per vertice ed export GLB.
- Node: `tools/compress.mjs`, `tools/ktx2.mjs`, `tools/shots.mjs`.
- pytest: i test nuovi stanno in `blender/tests/`.
- Il gioco: React Three Fiber.

**Spec:** `docs/CORRALEJO_RIFINITURA.md` e la sezione «Corralejo più simile al video» di `D:\3dGioia\storyboard\CLAUDE.md`. I fotogrammi del video sono in `D:\3dGioia\storyboard\riferimenti\luoghi\corralejo\video_tour\alehop_via_mare\`: privati, fuori dal repository.

Tutti i comandi partono da `D:\3dGioia\storyboard\our-little-world` (shell bash). Blender si chiama con `/d/programms/Blender/blender.exe`.

## Cosa cambia, in breve

- **Muri**: intonaco bianco pulito al posto di quello scrostato. Vale per l'angolo, la via al mare, i tre palazzi di fronte ad Ale-Hop e la casa dietro Makhoul. Spariscono le fioriere alle finestre.
- **Ale-Hop**: vetrina luminosa con scaffali colorati, fascia scura con la scritta e un'insegna verticale all'angolo.
- **La mucca**: grande come una vera, frisona, col collare arancione, il campanaccio e la scritta ALE-HOP sui fianchi. Niente piedistallo.
- **Davanti ad Ale-Hop**: un vaso bianco basso con un piccolo ulivo. I 4 alberi di fronte diventano ficus potati a palla. Il centro della scultura ad anello diventa una lente scura.
- **La via al mare**: lastre rosa-malva più grandi, posate sfalsate, con la striscia gialla tattile. Panchine in cemento, niente lucine appese.
- **Cartelloni e scritte**:
  - Makhoul Swimwear e Mantra Lounge;
  - Gorilla Tattoo con lo stemma grande;
  - Supermarket con HiperDino Express e le vetrofanie Fresh Cut e Snacks Corner;
  - la lavagna HOPLACO Full English Breakfast;
  - un espositore delle offerte;
  - anno 2011 beach.
- **Bossa Beach**:
  - casetta bianca con l'insegna di legno «BOSSA BEACH · Snack · Bar · Restaurant»;
  - davanti, una veranda di legno e vetro;
  - un leggio col menù e due bandiere;
  - un tavolino con un ombrellone a righe bianche e nere;
  - palme alte dietro.
- **Resta uguale**:
  - la pianta e la scala;
  - l'avenida, tranne i muri e gli alberi che si vedono dall'angolo;
  - la rotonda, le dune, la piazza, Roma e il resto del pianeta;
  - la luce (tramonto, ora blu, notte).

## Scelte di Claude (Daniele può cambiarle leggendo)

1. **Bar blu:** dal video leggo «Mantra Lounge». Se il nome è un altro, cambia solo la scritta.
2. **Supermercato:** dal video leggo «HiperDino Express». Metto solo il nome, senza il coccodrillo.
3. **Lucine appese:** tolgo quelle sopra l'avenida e sopra la via, perché nel video non ci sono. Restano i lampioni e le luci delle verande, quindi di sera la via resta illuminata.
4. **Niente loghi disegnati copiati:**
   - ombrelloni senza la marca di birra;
   - nello stemma di Gorilla Tattoo niente faccia di gorilla;
   - il Mantra ha una «M» semplice con un anello, senza le ali.

   Restano le scritte vere, la forma e i colori.
5. **Supermercato a due piani:** nel video ha un piano solo, ma abbassarlo scoprirebbe il retro di altri edifici. Il piano di sopra diventa un appartamento bianco con finestre in alluminio.
6. **I tre palazzi di fronte ad Ale-Hop:** cambiano solo intonaco e colore. Negozi e insegne si fanno nella parte «avenida».
7. **Immagini di confronto col video:** stanno in `riferimenti`, fuori dal repository, perché il repository è pubblico.

## Vincoli generali

- **Scala e pianta:** restano quelle di oggi. Nessun edificio o strada si sposta: «si migliora il Corralejo piccolo, con la sua scala e la sua pianta».
- **Aree intatte:** non si toccano dune, piazza, Roma e resto del pianeta. La luce resta (tramonto, ora blu, notte). Niente persone né auto.
- **Ricostruzione:** si ricostruisce solo la P6 con `build_corralejo.py -- full p6`.
- **Funzioni condivise** (`town.py`, `props_fabric.py`, `props_canarie.py`, `plants_canarie.py`): cambiano solo con parametri opzionali che, al valore predefinito, danno il risultato di oggi. `build_piazza.py` e `signs.py` non si toccano.
- **Insegne:** quelle vere si ridisegnano in codice con i font DejaVu. Nessun logo disegnato copiato, nessuna fotografia. I fotogrammi del video restano privati e non diventano texture.
- **Atlante `signs_carmen`:** si aggiungono rettangoli e basta. Un rettangolo già usato non si sposta più, perché servirà anche alle parti successive.
- **Repository:** niente commit né push se Daniele non lo chiede. Il video `CORRALEJO-…mp4` e i fotogrammi non entrano nel repository.
- **Peso e velocità della P6:**
  - compressa al massimo 6,5 MB (oggi 5,11 MB);
  - al massimo 364.000 facce (oggi 303.759);
  - fps nelle camere dell'esempio non più del 10% sotto la misura «prima» fatta nella stessa sessione.

## Da tenere d'occhio

1. **Qualcosa cambia fuori dall'esempio** (piazza, dune, Tapas Oscar, lungomare, Roma). Le foto «prima» e «dopo» di quelle aree devono differire solo per il rumore. Si controlla nel compito 7, passo «aree intatte».
2. **Gioia non passa più** tra l'avenida e la spiaggia (per la veranda, i cartelloni, le bandiere o le panchine). Il corridoio x 2,0–29,5, y 23,7–26,6 deve restare libero. Lo controllano `test_corridoio_libero` (compito 0) e il giro a piedi del compito 7.
3. **Il bianco abbaglia al tramonto o le insegne sono buie di notte.** Si controlla con le foto nelle tre luci, nel compito 7.
4. **Scritte specchiate, capovolte o che sfarfallano.** Lo controlla `test_insegne_leggibili_dal_davanti` (compito 5); ogni insegna sta ad almeno 1 cm dal muro.
5. **Il gioco diventa più lento o più pesante.** Lo controllano `test_budget_facce` (compito 0) e la misura di fps e peso nel compito 7.

## File

**Nuovi:**
- `blender/scripts/olw/signs_carmen.py`: atlante 2048 × 2048 per le rifiniture di Corralejo.
- `blender/tests/conftest.py` (percorso e fixture), `blender/tests/aiuti.py` (costanti e funzioni comuni dei test), `blender/tests/test_signs_carmen.py`, `blender/tests/test_esempio_alehop.py`.
- `tools/shots_esempio.json`.

**Da modificare:**

| File | Cosa cambia |
| --- | --- |
| `blender/scripts/olw/carmen_p6.py` | Sezioni 4a–4d (solo muri e alberi), 5a, 5b, 5c-1…5c-5, 6d, lucine (righe ~824–827) |
| `blender/scripts/olw/props_canarie.py` | `alehop_cow`, colori della griglia in `ring_sculpture` |
| `blender/scripts/olw/plants_canarie.py` | Nuova `clipped_ficus` |
| `blender/scripts/olw/props_fabric.py` | `parasol(..., stripes=None)` |
| `blender/scripts/olw/town.py` | `facade` passa `streak=st.get('streak', .5)` a `plaster_fn` |
| `blender/materials/materials.json` | Chiavi `RENDER` e `SIGN_CARMEN` |

**Prodotti dalla costruzione:**
- `assets/textures/web/signs_carmen_c.png` e `public/textures/signs_carmen_c.png` / `.ktx2`;
- `blender/scenes/cache/signs_carmen.json`;
- `public/world/corralejo_p6*`, `public/world/colliders.glb`, `public/world/planet.json`.

---

### Task 0: punto di partenza, copia di sicurezza e test di guardia

**File:** nuovi `blender/tests/conftest.py`, `blender/tests/aiuti.py`, `blender/tests/test_esempio_alehop.py`, `tools/shots_esempio.json`.

**Interfacce:**

Produce per i compiti dopo:
- in `conftest.py`, la fixture di sessione `p6`: il Sink di `carmen_p6.build()`, circa 22 s;
- in `conftest.py`, la fixture di sessione `geo`: `dict(V, F, M, Tn, UV, cen, nrm, uvc)`;
- in `aiuti.py`: `ROOT`, `MAT` (percorso di `materials.json`), `ZONE`, `CORRIDOIO`, `in_box(c, x0, x1, y0, y1) -> np.ndarray[bool]`, `sign_faces(geo, rect, mat='SIGN_CARMEN') -> np.ndarray[bool]`, `inst_pos(p6, key) -> np.ndarray (n, 3)`.

I file di test cominciano con `from aiuti import *` e `from olw import signs_carmen` quando serve: pytest mette `blender/tests` nel percorso, e `conftest.py` aggiunge `blender/scripts`.

- [ ] **Copia di sicurezza.** Copiare lo stato di oggi in `blender/scenes/versions/corralejo_p6_prima_esempio/`, con la stessa struttura di `corralejo_p6/`:
  - `scripts/olw` intera e `build_corralejo.py`;
  - `materials/`;
  - `public_world/` con `corralejo_p6*`, `colliders.glb` e `planet.json`;
  - un `LEGGIMI.txt` con data e motivo.

  Controllo: ogni copia ha lo stesso hash md5 dell'originale.
- [ ] **Scrivere `aiuti.py`:**

```python
import os, json
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MAT = os.path.join(ROOT, 'blender', 'materials', 'materials.json')
ZONE = {'arcata': (1.5, 10.7, 10.4, 21.45), 'casa_5b': (10.5, 16.4, 10.4, 21.4),
        'via_mare': (1.5, 29.9, 20.3, 32.4), 'ovest_W1_W3': (-22.4, -12.8, 10.7, 38.5)}
CORRIDOIO = (2.0, 29.5, 23.7, 26.6)

def in_box(c, x0, x1, y0, y1): return (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)
def sign_faces(geo, rect, mat='SIGN_CARMEN'):
    u0, v0, u1, v1 = rect; c = geo['uvc']
    return (geo['M'] == mat) & (c[:, 0] > u0) & (c[:, 0] < u1) & (c[:, 1] > v0) & (c[:, 1] < v1)
def inst_pos(p6, key): return p6.inst[key].m[:, :3, 3] if key in p6.inst else np.zeros((0, 3))   # m: (n, 4, 4)
```

  Le zone servono solo all'esempio. Si possono restringere solo per escludere un edificio che non ne fa parte, annotandolo nel test.
- [ ] **Scrivere `conftest.py`:**

```python
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

@pytest.fixture(scope='session')
def p6():
    from olw import carmen_p6
    return carmen_p6.build()

@pytest.fixture(scope='session')
def geo(p6):
    V, F, UV, M, Tn = p6.g.arrays(); M = np.asarray(M)
    idx = np.where((F[:, 3] >= 0)[:, None], F, np.c_[F[:, :3], F[:, :1]]); P = V[idx]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return dict(V=V, F=F, M=M, Tn=Tn[idx].mean(1), UV=np.asarray(UV), cen=P.mean(1), nrm=n, uvc=np.asarray(UV).mean(1))
```

  Il formato di `Tn` (per vertice) e di `UV` (per angolo di faccia) va controllato contro `Geo.arrays()`; se diverso, si adatta la fixture e non i test.
- [ ] **Scrivere i due test di guardia** in `test_esempio_alehop.py`. Restano verdi per tutto il lavoro.

```python
def test_corridoio_libero(p6):
    x0, x1, y0, y1 = CORRIDOIO
    for c in p6.col:
        p = np.asarray(c['pts'])
        if c['kind'] == 'hull':
            assert not (p[:, 0].max() > x0 and p[:, 0].min() < x1 and p[:, 1].max() > y0 and p[:, 1].min() < y1), c['name']

def test_budget_facce(geo):
    assert len(geo['M']) <= 364_000
```

- [ ] **Lanciare** `python -m pytest blender/tests -q`. Risultato atteso: `2 passed`. Oggi i 3 lampioni stanno a y 26,69–27,01 e le facce sono 303.759.
- [ ] **Scrivere `tools/shots_esempio.json`.** Le pose nuove si ottengono partendo dalla camera esistente più vicina e spostandola finché l'inquadratura somiglia al fotogramma. Ogni voce ha `"wait": 3`; il `time` è 0 = tramonto, 1 = ora blu, 2 = notte.

| Nome | Parte da | Fotogramma del video | `time` |
| --- | --- | --- | --- |
| `es_angolo` | `piazza_alehop_supermarket` | `v_00280` | 0, 1, 2 |
| `es_vetrina` | `strada_01_sabina_alehop_supermarket` | `v_00285` | 0 |
| `es_mucca` | `piazza_mucca_via_mare`, a 3 m dalla mucca | `v_00295` | 0 |
| `es_imbocco` | `strada_02_mucca_imbocco_mare` | `v_00305` | 0, 2 |
| `es_negozi` | `strada_03_discesa_negozi` | `v_00335` | 0 |
| `es_bossa` | dal lato sinistro della via a x ≈ 22, verso Gorilla e Bossa | `v_00350` | 0, 1, 2 |
| `es_spiaggia` | `strada_04_arrivo_spiaggia` | `v_00385` | 0 |
| `es_ritorno` | dalla fine della via verso l'avenida | `v_03606` | 0 |

- [ ] **Foto «prima» dell'esempio:**

  `node tools/shots.mjs tools/shots_esempio.json --out renders/corralejo/esempio/prima --size 1600x900`

  Si annotano fps e p95 di ogni camera.
- [ ] **Foto «prima» delle aree intatte, due volte** (`intatte_prima_a` e `intatte_prima_b`), per misurare il rumore. Liste: `tools/shots.json` (piazza), `shots_p2.json` (dune), `shots_p4.json` (lungomare), `shots_p5.json` (Tapas Oscar), `shots_roma.json`, `shots_juvenia.json`. Comando, una lista per volta:

  `node tools/shots.mjs tools/<lista>.json --out renders/corralejo/esempio/intatte_prima_a/<lista> --size 1600x900`

  `renders/` è ignorata da git.

### Task 1: atlante insegne `signs_carmen` e materiale `SIGN_CARMEN`

**File:**
- nuovi: `blender/scripts/olw/signs_carmen.py`, `blender/tests/test_signs_carmen.py`;
- da modificare: `blender/materials/materials.json`, `carmen_p6.py` (solo `_sign_panel_xy`).

**Interfacce:**

Produce:
- `signs_carmen.SIGNS: dict[str, (painter, (x, y, w, h))]`, in pixel su 2048 × 2048;
- `signs_carmen.build() -> dict[str, list[float]]`, con `[u0, v0, u1, v1]` e v verso l'alto come `signs.build()`;
- `signs_carmen.rects() -> dict` (legge la cache, altrimenti costruisce);
- `carmen_p6._sign_panel_xy(rect, cx, cy, z0, z1, w, face='-x', mat='SIGN')`.

Nei compiti dopo: `RC = signs_carmen.rects()` dentro `carmen_p6.build`.

**Le insegne** (testi letti dal video; font DejaVu; leggera grana come `signs._grain`):

| Nome | Pixel | Contenuto | Colori |
| --- | --- | --- | --- |
| `makhoul` | 1024 × 256 | «MAKHOUL» grande, lettere spaziate; sotto «SWIMWEAR» piccolo, spaziato | #2b3340 su #f3f1eb |
| `mantra` | 1024 × 384 | a sinistra una «M» bianca grande con un anello sottile sopra; a destra «Mantra Lounge» corsivo bianco | fondo #1f3f78 |
| `mantra_lotus` | 256 × 320 | fiore di loto a 7 petali, a linee; sotto 2 righe grigie illeggibili | #6f747a su #f3f1eb |
| `gorilla_badge` | 512 × 512 | disco #1e2430 con bordo bianco; «GORILLA» bianco ad arco con contorno nero; «TATTOO» su un nastro; «20» e «24» ai lati; 5 foglie di palma dietro il bordo alto; al centro uno scudo geometrico | fondo #f3f1eb |
| `gorilla_info` | 192 × 384 | stemma piccolo; «walk-ins welcome»; una riga; «OPEN / EVERY DAY / 10 to 10» | bianco su #16181c |
| `bossa_plank` | 768 × 256 | 5 assi di legno venate; «BOSSA BEACH» alto e stretto; sotto «SNACK · BAR · RESTAURANT» | assi #b8834f–#c99460, testo #1f2f5c |
| `bossa_menu` | 192 × 384 | cornice scura, carta crema, «MENÚ» in alto, 14 righe grigie (niente piatti né prezzi) | #3a2a1e, #f1e8d6, #7d756b |
| `bossa_flag` | 128 × 512 | bandiera a vela; «BOSSA BEACH» in verticale; cerchio arancione in alto | #f6f4ef, #1f2f5c, #e0782a |
| `alehop` | 768 × 192 | «ALE-HOP» | bianco su #1c222c |
| `alehop_blade` | 160 × 512 | «ALE-HOP» in verticale, ruotato di 90° | bianco su #1c222c |
| `alehop_cow` | 256 × 128 | rettangolo arrotondato con «ALE-HOP» dentro | bianco su #141414 |
| `supermarket` | 1024 × 192 | «SUPERMARKET» con contorno bianco di 3 px | #d42a2a su #f4c51c |
| `hiperdino` | 512 × 128 | «HiperDino Express» | #1e8a3c su #f4c51c |
| `fresh_cut` | 512 × 256 | «FRESH» rosso e «CUT» nero su bianco; striscia gialla diagonale con 5 cerchi-frutta (arancio, rosso, verde, giallo, viola) | #ffffff, #d42a2a, #f4c51c |
| `snacks_corner` | 512 × 256 | «Snacks Corner» nero grassetto; «FOOD & DRINK» piccolo; tratti gialli diagonali | #e9e9e6, #f4c51c |
| `ofertas_stand` | 256 × 384 | testata gialla con «OFERTAS · OFFERS» rosso; 6 riquadri colorati con cornice bianca (niente prezzi) | #f4c51c, #d42a2a |
| `hoplaco_board` | 256 × 384 | lavagna con «HOPLACO / FULL / ENGLISH / BREAKFAST» a gesso | bianco su #24282a |
| `anno2011` | 1024 × 160 | «anno » bianco, «2011» rosso, « beach» bianco; grassetto stretto | su #151515 |

- [ ] **Scrivere `test_signs_carmen.py`:**

```python
NOMI = {'makhoul', 'mantra', 'mantra_lotus', 'gorilla_badge', 'gorilla_info', 'bossa_plank', 'bossa_menu', 'bossa_flag',
        'alehop', 'alehop_blade', 'alehop_cow', 'supermarket', 'hiperdino', 'fresh_cut', 'snacks_corner',
        'ofertas_stand', 'hoplaco_board', 'anno2011'}
def test_atlante_ha_tutte_le_insegne(): assert NOMI <= set(signs_carmen.build())
def test_rettangoli_dentro_e_separati():   # ogni (x, y, w, h) di SIGNS dentro 2048x2048 e nessuna coppia sovrapposta
def test_ogni_insegna_ha_scritte():        # deviazione standard della luminanza > 18 in ogni rettangolo del PNG
def test_materiale_registrato():
    assert json.load(open(MAT))['SIGN_CARMEN'] == {'fam': 'sign', 'tex': 'signs_carmen_c.png', 'rough': 0.55, 'm': 'none'}
def test_texture_pronta_per_il_gioco(): assert os.path.exists(os.path.join(ROOT, 'public', 'textures', 'signs_carmen_c.ktx2'))
def test_pannello_usa_il_materiale_scelto():
    from olw.carmen_p6 import _sign_panel_xy
    assert set(_sign_panel_xy([0, 0, 1, 1], 0, 0, 0, 1, 1, face='+y', mat='SIGN_CARMEN').arrays()[3]) == {'SIGN_CARMEN'}
```

- [ ] **Lanciare** `python -m pytest blender/tests/test_signs_carmen.py -q`. Atteso: FAIL con `ModuleNotFoundError: olw.signs_carmen`.
- [ ] **Scrivere `olw/signs_carmen.py`** sul modello di `signs_roma.py`:
  - `W, H = 2048, 2048`;
  - percorsi `signs_carmen_c.png` in `WEB` e `PUB`; cache `blender/scenes/cache/signs_carmen.json`;
  - un pittore per ogni riga della tabella;
  - i rettangoli impaccati dall'alto a sinistra, con 8 px di margine.
- [ ] **Aggiungere** in `materials.json` `"SIGN_CARMEN": {"fam": "sign", "tex": "signs_carmen_c.png", "rough": 0.55, "m": "none"}`.
- [ ] **Aggiungere il parametro `mat='SIGN'`** a `_sign_panel_xy`. Le chiamate esistenti non cambiano.
- [ ] **Costruire l'atlante:** `cd blender/scripts && python -c "from olw import signs_carmen; signs_carmen.build()"`.
- [ ] **Codificare in KTX2** solo il file nuovo: copiarlo in una cartella temporanea `T` e lanciare `node tools/ktx2.mjs T public/textures`.
- [ ] **Lanciare** `python -m pytest blender/tests/test_signs_carmen.py -q`. Atteso: `6 passed`.
- [ ] **Controllo a occhio.** Comporre una tavola con le insegne dell'atlante accanto ai ritagli del video `_zoom_bossa.jpg`, `_zoom_manna.jpg` e `_zoom_dettagli.jpg`, salvarla in `riferimenti/.../confronti_esempio/insegne.jpg` e guardarla: le scritte devono essere nitide e leggibili.

### Task 2: muri bianchi puliti e niente fioriere nella zona dell'esempio

**File:**
- da modificare: `materials.json`, `town.py` (una riga in `facade`), `carmen_p6.py` (4a–4c, 5a, 5b, 5c-2, 5c-3, 5c-4: solo materiali, tinte e fioriere);
- test: `test_esempio_alehop.py`.

**Interfacce:**

Produce:
- il materiale `RENDER`;
- in `carmen_p6.py`: `WHITE_R = hexc('#f3f1eb', 0.0)`, `WARM_R = hexc('#ede7dc', 0.0)`, `CREAM_R = hexc('#efe5cc', 0.0)`;
- negli stili di `town`, il campo opzionale `'streak'`.

- [ ] **Scrivere i test:**

```python
@pytest.mark.parametrize('zona', ['arcata', 'casa_5b', 'via_mare', 'ovest_W1_W3'])
def test_niente_intonaco_rovinato(geo, zona):
    assert (in_box(geo['cen'], *ZONE[zona]) & (geo['M'] == 'PLASTER')).sum() == 0

def test_materiale_render():
    assert json.load(open(MAT))['RENDER'] == {'fam': 'std', 'set': 'whitewash', 'uv': 0.42, 'rough': 0.86, 'n': 0.35, 'neutral': 1, 'm': 'dirt'}

@pytest.mark.parametrize('zona', ['arcata', 'casa_5b', 'via_mare'])
def test_niente_fioriere_alle_finestre(p6, zona):
    for k in ('leaf_geranium', 'petal_geranium', 'petal_geranium_s'):
        t = inst_pos(p6, k)
        assert (in_box(t, *ZONE[zona]) & (t[:, 2] > 1.2)).sum() == 0
```

- [ ] **Lanciare** i test. Atteso: FAIL. Oggi ci sono `PLASTER` (1.472 facce nell'arcata, 1.827 nella casa 5b, 6.684 nei palazzi W1–W3) e i gerani alle finestre del supermercato e della casa 5b.
- [ ] **Aggiungere `RENDER` a `materials.json`** con il valore del test. È intonaco liscio: stessa texture della calce, rilievo più basso, alfa 0 = nessuno sporco.
- [ ] **In `town.facade`**, la chiamata a `plaster_fn` passa `streak=st.get('streak', .5)`.
- [ ] **In `carmen_p6.py`:**
  - negli stili di W1–W3 e della casa 5b: `wallmat='RENDER'`, `damage=0`, `streak=.1`; W1 con `plaster=CREAM_R`, W2, W3 e 5b con `WHITE_R`. Le finestre di 5b perdono `box=True`;
  - ogni `rbox(..., 'PLASTER', ...)` delle sezioni 5a, 5c-2, 5c-3 e 5c-4 diventa `'RENDER'` con `WHITE_R` (o `WARM_R` sugli edifici pari, per variare un poco);
  - le pietre di coronamento (`'STONE'`, tinta `#dfd6c6`) in 5a e 5c diventano `'RENDER'` `WHITE_R`;
  - si tolgono le fioriere `planter_box` e `geranium_box` del supermercato (righe ~596–610).
- [ ] **Lanciare** `python -m pytest blender/tests -q`. Atteso: tutti verdi.

### Task 3: l'angolo Ale-Hop (vetrina, insegne, mucca, vaso, ficus, anello)

**File:**
- da modificare: `carmen_p6.py` (4d, 5a, 6d), `props_canarie.py` (`alehop_cow`, `ring_sculpture`), `plants_canarie.py` (nuova `clipped_ficus`);
- test: `test_esempio_alehop.py`.

**Interfacce:**
- Usa: `RC` e `_sign_panel_xy(..., mat='SIGN_CARMEN')` dal compito 1; `WHITE_R` dal compito 2.
- Produce:
  - `PC.alehop_cow(seed=66, decal_rect=None) -> Geo`;
  - `PLC.clipped_ficus(seed=0, h=3.7, r=1.2) -> Plant`, con le foglie nell'istanza `leaf_ficus`.

- [ ] **Scrivere i test:**

```python
def test_mucca_come_nel_video():
    from olw import props_canarie as PC, signs_carmen
    V, F, UV, M, Tn = PC.alehop_cow(seed=66, decal_rect=signs_carmen.rects()['alehop_cow']).arrays(); M = np.asarray(M)
    assert 2.05 <= np.ptp(V[:, 0]) <= 2.35 and 1.55 <= V[:, 2].max() <= 1.80        # lunga e alta come una vera
    assert (M == 'BRASS').sum() > 0 and (M == 'SIGN_CARMEN').sum() == 2             # campanaccio, scritta sui due fianchi
    assert (np.abs(Tn[:, :3] - np.array([0xb8, 0x62, 0x2a]) / 255).max(1) < .06).sum() > 50   # collare arancione
    assert 'STONE' not in set(M)                                                    # niente piedistallo

def test_vaso_bianco_con_ulivo(geo):
    d = np.hypot(geo['cen'][:, 0] + .35, geo['cen'][:, 1] - 18.8) < 1.35
    assert not set(geo['M'][d]) & {'GRAVEL', 'STONE', 'PLASTER'} and (geo['M'][d] == 'BARKOLIVE').sum() > 0

def test_ficus_potati(p6):
    leaves = inst_pos(p6, 'leaf_ficus')
    for c in [c for c in p6.col if c['name'].startswith('hull_wood_p6_ficus_')]:
        x, y = np.asarray(c['pts'])[:, :2].mean(0); near = leaves[np.hypot(leaves[:, 0] - x, leaves[:, 1] - y) < 1.8]
        assert len(near) > 150 and near[:, 2].min() >= 1.8 and np.hypot(near[:, 0] - x, near[:, 1] - y).max() <= 1.35

def test_insegne_ale_hop(geo):
    RC = signs_carmen.rects()
    assert sign_faces(geo, RC['alehop']).sum() >= 2 and sign_faces(geo, RC['alehop_blade']).sum() >= 1
    assert sign_faces(geo, RC['alehop_cow']).sum() == 2
```

- [ ] **Lanciare** i test. Atteso: FAIL. La mucca di oggi è lunga 1,80 m e alta 1,48 m, ha un piedistallo `STONE` e non ha la scritta.
- [ ] **Riscrivere `PC.alehop_cow`**, sempre con il metodo SDF di oggi:
  - lunghezza muso–coda 2,20 m, garrese 1,32 m, testa lunga circa 0,50 m;
  - corna color crema #efe4cf curve in su e in avanti; orecchie orizzontali;
  - macchie nere #141414 su circa metà del corpo, con una macchia grande su ciascun fianco; bianco #f4f2ee; mammella #e89aa6; muso #c99a96;
  - collare di cuoio #b8622a alto 7 cm, con fibbia e campanaccio `BRASS` alto 16 cm sotto la gola;
  - 4 piastre scure #2a2a2a di 0,22 × 0,14 × 0,03 m sotto gli zoccoli;
  - con `decal_rect`: 2 quadrati `SIGN_CARMEN` di 0,55 × 0,28 m sulle macchie dei fianchi, 1 cm fuori dalla superficie.

  Si controlla con `grep -rn alehop_cow blender/scripts` che la usi solo la P6. In 5a: stessa posizione e rotazione; il collider diventa `col_box(..., (1.18, 21.55, .75), (2.25, .70, 1.50), yaw=math.radians(-135))`.
- [ ] **Vaso:** al posto di quello in travertino con ficus, gerani e sassi, a (−0,35; 18,8) va un vaso `RENDER` `WHITE_R` (lathe, raggio esterno 1,25 m, alto 0,45 m, bordo arrotondato). Dentro:
  - terra `SOIL`;
  - `olive_tree(seed=677, h=2.7, density=.8)` di `olw.plants_trees2`;
  - 3 `PLC.uvilla_clump` piccoli.

  Il collider resta quello di oggi.
- [ ] **Scrivere `PLC.clipped_ficus`:**
  - tronco dritto e pulito fino a 1,9–2,1 m;
  - chioma piena a ellissoide di semiassi (r, r, 0,85 r), fitta di `leaf_ficus` verdi #5f8a3c–#6d9a45.

  Va nelle 4 posizioni di 4d al posto di `ficus_tree` (`ficus_tree` non si modifica, la usa anche Roma), con gli stessi collider.
- [ ] **Ale-Hop (5a):**
  - fascia #1c222c, sporgente 0,5 m;
  - `RC['alehop']` sulla fascia ovest (al posto di `rects['carmen_alehop']`) e sulla parete di vetro nord;
  - `RC['alehop_blade']` di 0,45 × 1,6 m all'angolo nord-ovest, sopra la fascia, rivolta a −x;
  - la vetrina di Ale-Hop con `shelves=True`, fondo #f7f4ef e prodotti rosa #ef8fb1, menta #8fd3c0, giallo #f2d35b e azzurro #8cc4ea.
- [ ] **Scultura ad anello (6d):** in `ring_sculpture`, le celle della griglia diventano grafite #2a2d31 a basso contrasto, così il centro sembra una lente scura come in `v_00275`.
- [ ] **Lanciare** `python -m pytest blender/tests -q`. Atteso: tutti verdi.

### Task 4: la via al mare (pavimento, panchine, cartelloni, lucine)

**File:**
- da modificare: `carmen_p6.py` (5c-1, 5c-2 nella parte di strada, 5c-5, righe ~824–827);
- test: `test_esempio_alehop.py`.

**Interfacce:**
- Usa: `RC` dal compito 1.
- Produce in `carmen_p6.py`:
  - `_bevel_tiles(..., bond=0.0)`: sfalsamento delle file, 0,5 = a correre; 0 = come oggi;
  - `_aframe_board(rect, w=.60, h=.95, frame_tint=hexc('#2f63a8', .2)) -> Geo`: lavagna a cavalletto, insegna sulle due facce;
  - `_poster_stand(rect, w=.70, h=1.10) -> Geo`: espositore bianco su base nera con ruote, poster sulle due facce.

- [ ] **Scrivere i test:**

```python
def test_lucine_tolte_sopra_le_strade(p6):
    s = np.array([l['pos'] for l in p6.lights if l.get('kind') == 'string'] or np.zeros((0, 3)))
    assert (in_box(s, -13.0, 23.2, 17.0, 29.0)).sum() == 0

def test_striscia_tattile(geo):
    o = in_box(geo['cen'], 1.8, 29.75, 21.35, 28.65) & (np.abs(geo['Tn'][:, :3] - np.array([0xc9, 0xa3, 0x5b]) / 255).max(1) < .07)
    assert o.sum() >= 40 and geo['cen'][o, 1].min() > 24.6 and geo['cen'][o, 1].max() < 25.6

def test_cartelloni_in_strada(geo):
    RC = signs_carmen.rects()
    assert sign_faces(geo, RC['hoplaco_board']).sum() >= 2 and sign_faces(geo, RC['ofertas_stand']).sum() >= 2
```

- [ ] **Lanciare** i test. Atteso: FAIL. Oggi nel riquadro delle lucine ci sono 12 lampadine, e non ci sono la striscia né i cartelloni.
- [ ] **Pavimento (5c-1):** `_bevel_tiles(1.80, 29.75, 21.35, 28.65, sx=.90, sy=.45, bond=.5, ...)` con:
  - `pal=MAUVE_PAL = [hexc(c) for c in ('#bfa39b', '#b39893', '#c8aca2', '#ab918c', '#c4a395', '#b89f99')]` (campionati dal video, `v_03596`–`v_03616`);
  - `mortar_hex='#8a7b77'`;
  - per la striscia tattile, `border_fn` uguale alla fila con il centro più vicino a y = 25,0, e `border_pal` uguale a `('#c9a35b', '#c29b55', '#cfa963')`.

  Sopra la striscia vanno 6 nervature lungo la via (`PC.rail_bar` su un percorso che segue `_beach_z`, larghe 25 mm e alte 5 mm, stessa tinta). Le strisce chiare ai bordi si tolgono. Restano i cordoli, il collider della via e la pendenza.
- [ ] **Panchine (5c-5):** al posto di `PC.seafront_bench` vanno blocchi di cemento `rbox(1.90, .48, .44, .03, 'STONEFINE', hexc('#cfccc5', .12))` nelle stesse posizioni. I lampioni restano.
- [ ] **Lucine:** si tolgono le 4 file sopra l'avenida e sopra la via (righe ~824–827).
- [ ] **Cartelloni:**
  - si tolgono la lavagna col cuore (riga ~626) e le cassette di frutta (righe ~627–628);
  - a (3,40; 27,55) va `_aframe_board(RC['hoplaco_board'])`, girata di 15° verso la via;
  - a (8,60; 27,75) va `_poster_stand(RC['ofertas_stand'])`;
  - entrambi poggiano su `_beach_z(x)`.
- [ ] **Lanciare** `python -m pytest blender/tests -q`. Atteso: tutti verdi, compreso `test_corridoio_libero`.

### Task 5: i negozi ai due lati della via

**File:**
- da modificare: `carmen_p6.py` (5c-2, 5c-3 a–c, 5c-4);
- test: `test_esempio_alehop.py`.

**Interfacce:**
- Usa: `RC`, `RENDER`, `WHITE_R` e `WARM_R`, `_sign_panel_xy`.
- Produce in `carmen_p6.py`: `_celosia(x0, x1, y, z0, h, tint, face='-y', cell=.20) -> Geo`. È un parapetto di blocchi traforati a croce, spesso 0,10 m.

- [ ] **Scrivere i test:**

```python
NEGOZI = ['makhoul', 'mantra', 'mantra_lotus', 'gorilla_badge', 'gorilla_info', 'supermarket', 'hiperdino',
          'fresh_cut', 'snacks_corner', 'anno2011']
@pytest.mark.parametrize('nome', NEGOZI)
def test_insegne_dei_negozi(geo, nome): assert sign_faces(geo, signs_carmen.rects()[nome]).sum() >= 1

def test_insegne_leggibili_dal_davanti(geo):
    q = (geo['M'] == 'SIGN_CARMEN') & (np.abs(geo['nrm'][:, 2]) < .3)
    for i in np.where(q)[0]:
        v = geo['V'][geo['F'][i]]; n = geo['nrm'][i]; destra = np.cross(-n, [0, 0, 1])
        assert np.dot(v[1] - v[0], destra) > 0 and (v[3] - v[0])[2] > 0       # non specchiata, non capovolta
```

- [ ] **Lanciare** i test. Atteso: FAIL (insegne assenti).
- [ ] **Supermercato (5c-2):**
  - fascia gialla #f4c51c;
  - `RC['supermarket']` sulla fascia sud (larga 4,60 m) e su quella ovest (3,45 m);
  - `RC['hiperdino']` di 1,40 m sulla fascia ovest vicino all'angolo;
  - al piano di sopra niente persiane né cornici di legno: finestre `WINDOW` con telaio `PAINTMETAL` #4a4f55;
  - sul vetro sud, 2 cm davanti al vetro e rivolte a −y: `RC['fresh_cut']` a x 4,0–6,2 e z 0,9–2,0, e `RC['snacks_corner']` a x 6,6–8,8.
- [ ] **Hoplaco (5c-4 a):**
  - il parapetto del balcone: al posto di `pipe_rail` va `_celosia(9.9, 19.5, 28.10, z_h + 3.26, .95, hexc('#3f8f6b', .15))`;
  - la tenda tinta unita `stripes=('#2f6fa3', '#2f6fa3')`;
  - i tavoli restano.
- [ ] **anno 2011 beach (5c-4 b):**
  - il bar diventa scuro: `bar_w` #1f1d1b e le doghe #2b2724;
  - `RC['anno2011']` di 3,3 m a z 2,75–3,25, rivolta a −y su y 28,60;
  - sotto, una mantovana crema: `PR.awning`, strisce `('#efe6d2', '#efe6d2')`;
  - sul tetto del bar `_celosia` bianca (x 19,6–23,6, alta 0,9 m);
  - sedie `bistro_chair` alternate nei toni #4f8a64 e #e4a0a0;
  - ombrelloni bianchi;
  - la pergola e le sue lucine restano.
- [ ] **Makhoul (5c-3 a):** `RC['makhoul']` di 3,6 m (al posto di `rects['carmen_makhoul']`); vetrina con telaio scuro.
- [ ] **Mantra Lounge (5c-3 b):**
  - pannello blu `PAINTMETAL` #1f3f78 largo 3,4 m (x 15,4–18,8) con sopra `RC['mantra']`;
  - due casse nere 0,22 × 0,18 × 0,32 m a z_b + 2,55;
  - `RC['mantra_lotus']` di 0,8 m sul muro bianco a x 19,0–19,9;
  - si toglie la pedana di legno; i 2 tavoli restano sul selciato.
- [ ] **Gorilla Tattoo (5c-3 c):**
  - `RC['gorilla_badge']` di 1,7 × 1,7 m centrato a x 22,6, con la cima a z_g + 4,40;
  - finestre con telaio nero #16181c;
  - sul vetro `RC['gorilla_badge']` di 0,9 m e `RC['gorilla_info']` di 0,45 × 0,9 m accanto alla porta.
- [ ] **Lanciare** `python -m pytest blender/tests -q`. Atteso: tutti verdi.

### Task 6: Bossa Beach come nel video

**File:**
- da modificare: `carmen_p6.py` (5c-3 d), `props_fabric.py` (`parasol`);
- test: `test_esempio_alehop.py`.

**Interfacce:**
- Usa: `RC`, `_sign_panel_xy`, `WHITE_R`.
- Produce: `PR.parasol(seed=0, r=1.30, h=2.45, color='#ece2cf', open_=True, base='iron', stripes=None)`. Con `stripes=(c1, c2)` gli spicchi si alternano tra i due colori.

- [ ] **Scrivere i test:**

```python
def test_bossa_come_nel_video(geo, p6):
    RC = signs_carmen.rects()
    for n in ('bossa_plank', 'bossa_menu', 'bossa_flag'): assert sign_faces(geo, RC[n]).sum() >= 1, n
    assert (in_box(geo['cen'], 24.2, 28.2, 21.3, 23.7) & (geo['M'] == 'GLASS')).sum() >= 6     # veranda di vetro
    assert any(np.asarray(c['pts'])[:, 0].min() <= 24.4 and np.asarray(c['pts'])[:, 0].max() >= 28.0
               and np.asarray(c['pts'])[:, 1].max() >= 23.4 for c in p6.col if 'bossa' in c['name'])
    s = np.array([l['pos'] for l in p6.lights if l.get('kind') == 'string'] or np.zeros((0, 3)))
    assert in_box(s, 24.2, 28.3, 21.3, 23.7).sum() == 0                                       # via le lucine della pergola

def test_ombrellone_a_righe():
    from olw import props_fabric as PF
    t = {tuple(np.round(x[:3], 2)) for x in PF.parasol(seed=1, stripes=('#f4f2ec', '#1b1b1b')).arrays()[4]}
    assert any(max(c) < .15 for c in t) and any(min(c) > .85 for c in t)
```

- [ ] **Lanciare** i test. Atteso: FAIL.
- [ ] **La casetta:** `RENDER` `WHITE_R` al posto del `PLASTER` #e2d2b8. `RC['bossa_plank']` di 3,30 × 1,05 m a z_bo + 3,00–4,05, rivolta a +y, con una cornice `WOOD` #b47842 di 4 cm.
- [ ] **La veranda**, al posto della pergola. Pianta x 24,30–28,10, y 21,36–23,50.
  - montanti `WOOD` `tw_b` da 0,12 m a x 24,30, 25,57, 26,83 e 28,10 sul fronte, e a metà dei due lati;
  - trave di gronda alta 0,22 m a z 2,51–2,73, tetto piano con 0,10 m di sporto;
  - vetri `GLASS` da 0,10 a 2,45 m, con traverso di legno a 0,95 m e telai `PAINTMETAL` #2a2a2a da 3 cm;
  - ingresso largo 0,9 m sul fronte, verso ovest;
  - dentro, i 2 tavoli con le sedie di vimini e la luce calda di oggi;
  - si toglie la fila di lucine (riga ~677);
  - collider `col_box(sk, 'hull_stone_p6_bossa_beach', (26.20, 22.43, z_bo + 1.4), (3.90, 2.20, 2.80))`.
- [ ] **Il leggio:** `RC['bossa_menu']` 0,6 × 1,25 m su due gambe di legno, a (23,95; 23,10).
- [ ] **Le bandiere:** 2 bandiere a vela `RC['bossa_flag']` di 0,55 × 2,2 m su pali `METAL` alti 6,5 m, dietro la casetta, a (25,0; 20,2) e (27,4; 20,2). La vela va da z 4,1 a 6,3, così si vede sopra il tetto come in `v_00350`, e non tocca l'ombrellone del tavolino. Se un collider esistente occupa uno dei due punti, si sposta il palo di poco lungo x.
- [ ] **Il tavolino in fondo:** a (29,0; 22,4), con 2 sedie `bistro_chair` nei toni #e3b23c e #8d8f8f e `PR.parasol(seed=771, r=1.0, stripes=('#f4f2ec', '#1b1b1b'))`.
- [ ] **Le palme:** 2 `PLC.canarian_palm` alte 7,8 e 8,4 m dietro la casetta (x 25–28,5, y 18,5–20,3). Vanno in punti dove nessun collider esistente le tocca, in modo che si vedano sopra il tetto come in `v_00350`.
- [ ] **Lanciare** `python -m pytest blender/tests -q`. Atteso: tutti verdi, compreso `test_corridoio_libero`.

### Task 7: costruzione, cottura e verifica nel gioco

**File:** prodotti in `public/world/` e foto in `renders/corralejo/esempio/`. Le tavole col video vanno in `D:\3dGioia\storyboard\riferimenti\luoghi\corralejo\video_tour\confronti_esempio\`.

- [ ] **Test:** `python -m pytest blender/tests -q`. Atteso: tutti verdi.
- [ ] **Costruire e cuocere:**

  `cd blender/scripts && /d/programms/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P build_corralejo.py -- full p6`

  Atteso: codice d'uscita 0; nel registro `p6 baked` e gli export di `corralejo_p6*`. Nessun benchmark del gioco durante la cottura.
- [ ] **Comprimere:** `node tools/compress.mjs public/world`. Atteso: `corralejo_p6.glb` + `_inst` + `_trans` ≤ 6,5 MB in tutto.
- [ ] **Foto «dopo» dell'esempio** con le stesse camere e opzioni del compito 0, in `renders/corralejo/esempio/dopo`. fps e p95 di ogni camera devono stare entro il 10% delle foto «prima».
- [ ] **Aree intatte:** foto «dopo» delle 6 liste in `intatte_dopo/<lista>`, poi per ogni lista:

  `python tools/compare_shots.py renders/corralejo/esempio/intatte_prima_a/<lista> renders/corralejo/esempio/intatte_dopo/<lista> renders/corralejo/esempio/confronto/<lista> --noise renders/corralejo/esempio/intatte_prima_b/<lista>`

  Atteso: ogni foto dentro il rumore. Fanno eccezione le zone dove si vede la P6 (per esempio la fine della via vista dal lungomare): lì si controlla la mappa di calore.
- [ ] **Tavole col video**, una per camera, salvate in `confronti_esempio/<camera>.jpg`:

  `python tools/side_by_side.py <out>.jpg renders/corralejo/esempio/dopo/<camera>.jpg "Gioco" <fotogramma> "Video"`

  Più una tavola «prima / dopo» per ciascuna delle camere `es_angolo`, `es_imbocco` ed `es_bossa`.
- [ ] **Guardare ogni immagine**, nelle tre luci. Si cercano: muri bruciati al tramonto, insegne illeggibili o buie di notte, scritte specchiate, oggetti che fluttuano o compenetrano, buchi dietro il supermercato.

  Se qualcosa non va: si corregge, si torna al primo passo di questo compito, si annota cosa era.
- [ ] **Giro a piedi nel gioco.**
  1. Riavviare il server Vite: ci sono file nuovi in `public/` (vedi la trappola nella memoria del metodo).
  2. Partire dall'angolo Ale-Hop e correre fino alla spiaggia lungo la via, a destra, al centro e a sinistra.

  Atteso: Gioia non si ferma e non si incastra.

### Task 8: mostrare a Daniele e fermarsi

- [ ] **Mandare a Daniele** le tavole «gioco / video» e «prima / dopo», con 5–6 righe su cosa è cambiato e sulle scelte di Claude elencate sopra. Poi **fermarsi**: niente altre parti senza il suo via.
- [ ] **Se chiede modifiche:** applicarle, rifare il compito 7, mostrare di nuovo.
- [ ] **Dopo il suo sì:**
  - salvare la versione in `blender/scenes/versions/corralejo_esempio/` con la stessa struttura di `corralejo_p6/`, più un `LEGGIMI.txt` con data, peso e fps;
  - aggiornare `PROGRESS.md`, il `CLAUDE.md` del progetto e la memoria `corralejo-video-tour`.

  Commit solo se lo chiede lui.
