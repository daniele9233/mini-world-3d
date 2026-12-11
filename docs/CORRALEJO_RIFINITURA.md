# Corralejo più simile al video — progetto breve

Deciso da Daniele il 10/12/2026. Sostituisce `CORRALEJO_SCALA_VERA.md`, scartato lo stesso giorno.

## Perché

Il Corralejo del pianeta (porzioni P0–P6) è «simile ma non uguale» al posto vero. Daniele vuole renderlo più simile al video del tour a piedi (`CORRALEJO-Fuerteventura-The-ULTIMATE-full-tour_001_1080p.mp4`), **senza rifarlo in scala vera**: 2,5 km e circa 120 edifici sarebbero troppi.

## Cosa si fa (richieste di Daniele)

1. **Angolo Ale-Hop e via verso il mare**: migliore qualità, cartelloni e scritte, sistemare il bar Bossa Beach.
2. **Avenida**: qualche negozio in più.
3. **Lungomare**: sistemato, con cartelloni e scritte.
4. **Lobos e Lanzarote** all'orizzonte.
5. **Più coerenza realistica in tutto il paese**:
   - calce bianca pulita con infissi blu e verdi, al posto dell'intonaco invecchiato;
   - palme e piante delle Canarie, al posto degli alberi toscani;
   - insegne, marciapiedi e lampioni come nel video;
   - strade più simili al video, senza la scala reale.
6. **Calle Geranio con casa loro (P7)**: «va messa, è importante, è dove viviamo».
7. **Tapas Oscar, le sue vie e il lungomare**: molto simili al video.

## Cosa non si fa

- Niente scala vera e niente pagine separate.
- Non si toccano dune, piazza, Roma e resto del pianeta. Come sempre, si dimostra con le foto prima e dopo.
- La luce resta quella di adesso: tramonto, ora blu, notte.
- Niente persone né auto copiate dal video.

## Scelte di Claude (Daniele può cambiarle)

- **Scala e pianta restano quelle di oggi.** Cambia l'aspetto: facciate, insegne, pavimenti, arredo, piante. Le posizioni si spostano solo un poco, dove serve a somigliare al video.
- **Lobos e Lanzarote** sono sagome lontane all'orizzonte, viste da spiaggia, lungomare e porto. Non sono isole sul terreno: il 6/12 Daniele le aveva tolte dal pianeta.
- **Riferimenti**:
  - il video, per l'aspetto;
  - Street View e le foto già raccolte, dove il video non arriva (Calle Geranio).
- **Insegne e cartelloni** si ridisegnano da codice (`olw/signs.py`), come finora.
- **Ogni parte comprende i suoi ritocchi di coerenza** (calce, piante, strade, lampioni). Alla fine si fa un passaggio su tutto il paese.

## Come si procede

1. **Esempio**: angolo Ale-Hop, via verso il mare e Bossa Beach. Si mostra nel gioco vero, accanto ai fotogrammi del video, e si aspetta il via.
2. Poi una parte alla volta, ognuna mostrata e salvata a parte in `blender/scenes/versions/`:
   - avenida;
   - lungomare con Tapas Oscar e le sue vie;
   - Calle Geranio;
   - Lobos e Lanzarote;
   - passaggio finale su tutto il paese.

   L'ordine può cambiare se Daniele lo chiede.
3. Stessa pipeline e stessa qualità della piazza: `blender/scripts/build_corralejo.py`, toolkit `olw`, cottura per vertice.

## Aggiornamento del 10/12 pomeriggio

- **Esempio fatto e tenuto** da Daniele («il lavoro che hai fatto mi sembra buono e lo terrei»): salvato in `blender/scenes/versions/corralejo_esempio/`.
- Daniele: «ti sei concentrato troppo su dettagli come la mucca o altre cose». **Le sue priorità adesso:**
  1. l'avenida un po' più lunga;
  2. il lungomare realistico come quello del video;
  3. le vie per arrivare a Tapas Oscar corrette e coerenti con il video;
  4. casa loro in Calle Geranio (P7).
- L'avenida più lunga **cambia la pianta**, che finora doveva restare quella di oggi. Come allungarla senza toccare le dune è da decidere con Daniele.
- Prima la struttura (lunghezza delle vie, incroci, dove stanno i posti, volumi), poi l'aspetto. Gli oggetti piccoli vengono per ultimi, e solo se servono.
- Lobos e Lanzarote, i negozi in più sull'avenida e il passaggio finale vengono dopo queste quattro priorità.
- Bozza P7 del 6/12: `blender/scripts/olw/geranio_p7.py`, dalle 3 foto di Daniele, render in `renders/corralejo/p7/`. Non è mai stata approvata e `build_corralejo.py` la esclude.

## Aggiornamento dell'11/12

- **Fatto e approvato il 10/12:** avenida più lunga, lungomare, vie per Tapas Oscar, casa loro (P7 + P8, `corralejo_p78`), insegne del lungomare, Lobos e Lanzarote (`corralejo_insegne_isole`).
- **Passaggio finale su tutto il paese** (Daniele: «prosegui il lavoro fino alla fine, massima qualità», senza domande): calce bianca pulita al posto dell'intonaco scrostato, niente cantonali né cornici di pietra, infissi blu e verdi, tapparelle sui palazzi nuovi, zoccoli dipinti o di pietra lavica, rosmarino sostituito da aloe nei vasi del lungomare. Dettagli in `CORRALEJO_ART.md` («Case di tutto il paese»).
- Gli alberi «toscani» erano pochi: l'unico ulivo è quello nel vaso bianco all'angolo Ale-Hop, che c'è anche nel video, e resta. I ficus potati e le palme sono già quelli del video.

