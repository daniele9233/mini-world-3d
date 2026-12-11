# Corralejo in scala vera — progetto

> **Scartato il 10/12/2026 da Daniele**, dopo averlo approvato: niente scala vera. Si migliora il Corralejo piccolo, vedi `CORRALEJO_RIFINITURA.md`. Questo file resta solo come storia; i dati raccolti (percorso, posizioni OSM, cosa si vede nel video) restano utili come riferimento.

Bozza del 10/12/2026. Le scelte segnate *(scelta di Claude)* erano proposte.

---

## 1. Perché

Daniele vuole che Corralejo, nel mondo, sia **uguale alla realtà**. Il riferimento è il video del tour a piedi
`CORRALEJO-Fuerteventura-The-ULTIMATE-full-tour_001_1080p.mp4`, nella cartella del progetto (75:30, 1080p, 60 fps, grandangolo su gimbal).

È il posto di tutti i giorni di Daniele e Gioia: deve riconoscersi a colpo d'occhio, insegna per insegna.

Il Corralejo che c'è oggi sul pianeta (porzioni P0–P6) è «simile ma non uguale», per quattro motivi:
- è compresso circa 1:10;
- ha poche insegne;
- ha intonaco invecchiato e alberi da Toscana;
- ha una luce bassa e dorata, mentre il video è a mezzogiorno con il cielo blu.

## 2. La scelta di fondo (decisa da Daniele il 10/12)

| | Approccio | Esito |
| --- | --- | --- |
| A | Restare sul pianeta piccolo, compressa circa 1:7, con solo i punti più riconoscibili (circa un edificio su cinque) | Scartato: sarebbe un riassunto del video, non una copia |
| **B** | **Corralejo in scala vera, come luogo a parte** | **Scelto** |

Con B il pianeta resta piccolo e intatto: piazza, Corralejo piccolo, dune e Roma restano come sono.

---

## 3. Cosa si costruisce

### 3.1 Il percorso del video

| # | Tratto | Minuti | Cosa si vede (da copiare) |
| --- | --- | --- | --- |
| 1 | Av. Ntra. Sra. del Carmen, in discesa verso nord | 0:05–4:25 | doppia carreggiata con ciclabile, marciapiedi rosati con le strisce tattili gialle, palme nello spartitraffico, cartelli H10, Asia Garden, CC Plaza e Rock Cafe, negozi di souvenir con la merce fuori, il Restaurant Grill, le palazzine bianche, la scultura a cuore, la rotonda con il Gambito |
| 2 | Angolo Ale-Hop (la mucca) e supermercato con l'insegna gialla SUPERMARKET, poi la via verso il mare | 4:25–6:25 | vetrine, panchine, palme, negozi di costumi; in fondo il mare con Lobos |
| 3 | Spiaggia (zona Waikiki) e passerella di legno | 6:25–9:30 | sabbia, lettini e ombrelloni, muro bianco, passerella, scogli |
| 4 | Lungomare, prima parte | 9:30–17:45 | Recoveco, La Vela, La Marina, la costa di lava, il cartello con le frecce delle distanze, la spiaggetta, le lettere CORRALEJO |
| 5 | Lungomare, seconda parte, e paese vecchio | 17:45–24:05 | ristoranti sulla spiaggia con le ringhiere blu, El Pescador, Plaza Félix Estévez con il lampione a quattro globi, La Placita, i vicoli con i souvenir, Bernabé, Alegría, Calle la Iglesia (dove c'è Tapas Oscar) |
| 6 | Porto vecchio | 24:05–33:20 | barche alla fonda, la spiaggetta con l'acqua trasparente, il molo, l'ufficio turistico con la statua di bronzo, il catamarano sulla sabbia, verso il porto turistico |
| 7 | Ritorno | 46:56–75:30 | la stessa strada al contrario, utile per vedere i lati opposti. Poi l'avenida continua **oltre la partenza** fino alla rotonda con i cartelli per La Oliva e Puerto del Rosario (73:56) e al cartellone Dune Buggy (74:56) |

- Il tratto 33:20–46:56 è escluso (scelta di Daniele).
- All'andata il cielo è limpido, al ritorno nuvoloso: si usa l'andata *(scelta di Claude)*.

### 3.2 Dove sta: dati di OpenStreetMap (scaricati il 10/12)

**Riferimento** *(scelta di Claude)*:
- origine all'ingresso di Ale-Hop (28,73565 N, 13,86878 O);
- x verso est, y verso il nord vero;
- z = quota sul livello del mare, in metri.

| Punto | x, y (m) | Punto | x, y (m) |
| --- | --- | --- | --- |
| Ale-Hop (origine) | 0, 0 | Edelweiss (accanto) | −27, 35 |
| Via verso il mare (in OSM «Hoplaco») | da −18 a 91, y ≈ 17 | Beach Bar Waikiki | 154, −98 |
| Rock Cafe / CC Plaza | −84, −138 / −103, −146 | Asia Garden | −96, −177 |
| Recoveco | 111, 69 | La Vela | 123, 134 |
| La Marina | 149, 208 | Mojito Beach Bar | 152, 254 |
| Taberna Fogalera | 132, 280 | Restaurante El Pescador | 92, 380 |
| Plaza Félix Estévez | circa 103, 380 | Statua «La mujer del pescador» | 175, 377 |
| **Tapas Oscar** (Calle la Iglesia 17) | 134, 487 | Muelle (porto dei traghetti) | 565, 567 |
| **Calle Geranio** (in OSM «Calle Geraneo») | circa −191, 184 | Fine sud dell'avenida in OSM | −429, −1415 |

**Misure**
- Il percorso dell'andata più il prolungamento del ritorno fa circa **2,5 km**.
- Il corridoio da costruire è largo circa **1,3 km** e lungo circa **2 km**.
- In OSM ci sono circa **120 edifici** entro 40 m dalle vie del percorso. Molti sono blocchi con più negozi, quindi le vetrine e le insegne sono diverse centinaia.
- Calle Geranio sta circa 200 m a ovest dell'avenida e **non compare nel video** (vedi 3.6).

### 3.3 Cosa si copia e cosa no

**Si copia** tutto quello che è fisso o fa parte del posto:
- gli edifici, con piani, campate, balconi, colori e tetti;
- insegne, tende, manifesti, cartelloni, lavagne dei menu;
- la merce esposta fuori dai negozi: cappelli, gonfiabili, calamite;
- i tavolini e gli ombrelloni dei locali;
- lampioni, panchine, cestini, paletti, cartelli stradali, rastrelliere con le bici;
- palme, alberi, fioriere e cactus;
- pavimenti, cordoli e segnaletica a terra;
- la spiaggia con lettini e ombrelloni, gli scogli e il mare;
- le barche;
- le sculture: la mucca, il cuore, le lettere CORRALEJO, le statue.

**Non si copia:**
- persone e auto (decisione di Daniele);
- nessun altro veicolo, né in movimento né parcheggiato: moto, monopattini, bus, il trenino turistico *(scelta di Claude)*;
- animali e oggetti di passaggio, come asciugamani o borse *(scelta di Claude)*.

**Cartelloni con la foto di una persona vera**: grafica e scritte uguali; la persona si ridisegna nello stile del mondo, con la stessa posa e gli stessi colori, ma senza copiarne il volto *(scelta di Claude)*.

**Scritte**: si ridisegnano nitide da codice, copiando font, colori e impaginazione dal video. Le grafiche troppo complesse da ridisegnare (murales, foto dei piatti sui menu) si ricavano dai fotogrammi, raddrizzate e ripulite, e restano solo sul PC *(scelta di Claude)*.

### 3.4 Aspetto

- **Qualità della piazza approvata** (decisione di Daniele): stessa resa, cioè materiali per famiglia, luce cotta per vertice, sole in tempo reale con ombre morbide e la stessa post-produzione.
- **Materiali del posto**, presi dal video:
  - calce bianca pulita e infissi blu o verdi;
  - marciapiedi rosati, cemento stampato a disegno di pietre sul lungomare, mattoni rossi sul molo;
  - asfalto con ciclabile e strisce;
  - lava nera, sabbia dorata, acqua turchese trasparente sulle secche.
- **Luce: mezzogiorno con il cielo blu limpido**, come all'andata *(scelta di Claude; Daniele non ha obiettato)*. Restano anche l'ora blu e la notte con le luci accese.
- **Orizzonte**: mare aperto, Isla de Lobos e Lanzarote alle distanze vere (vedi 3.7), colline vulcaniche nell'entroterra.

### 3.5 Come ci si arriva e come si gioca *(scelta di Claude)*

- Dal pianeta: l'aereo ha una nuova destinazione, «Corralejo». All'arrivo c'è una dissolvenza, poi si comincia dal punto di partenza del video (0:05), girati verso nord. Quando c'è G8, si arriva invece davanti a casa loro.
- Gioia cammina e corre con la stessa camera e le stesse 3 distanze. Si urta tutto: niente muri da attraversare.
- Con «Torna al pianeta» (dal menu o in aereo) si riappare al Corralejo piccolo.
- Ultima porzione:
  - le scritte all'arrivo in ogni zona;
  - le sedute: Tapas Oscar, le panchine, la scalinata della spiaggia;
  - i punti dei ricordi, con testo segnaposto;
  - l'audio: onde, vento, gabbiani, porto.

  Nessun fatto inventato sulla loro storia.

### 3.6 Casa loro (decisione di Daniele del 10/12: sì)

Calle Geranio non è nel video, ma **si aggiunge**: Calle Geranio con la loro casa (quella già scelta per P7) e le vie fino all'avenida, rifatte da Street View. Sono circa 250 m in più, con una porzione apposta (G8).

### 3.7 Lobos e Lanzarote (decisione di Daniele del 10/12: sì)

Il 6/12 Daniele li aveva tolti dal pianeta piccolo. Nel video però si vedono spesso: Lobos dalla spiaggia e dal porto, Lanzarote dal lungomare. In scala vera **stanno all'orizzonte, alle distanze vere**. Sul pianeta piccolo restano tolti.

---

## 4. Cosa non si fa

- **Il pianeta non si tocca**: piazza, Corralejo piccolo (P0–P6), dune e Roma restano come sono. L'unica aggiunta è la destinazione dell'aereo. Si dimostra come nelle porzioni precedenti, confrontando le foto prima e dopo.
- **P7** (Calle Geranio sul pianeta piccolo) resta ferma finché Daniele non decide *(scelta di Claude)*.
- **Niente interni in cui entrare.** Dietro le vetrine si vede una stanza semplice con la merce o i tavoli *(scelta di Claude)*.
- Niente dune in scala vera, niente Grandes Playas, niente parti del paese lontane dal percorso (salvo 3.6).
- Niente video di gioco, benchmark completi o relazioni, se non vengono chiesti.
- Niente servizi a pagamento: tutto in locale e gratis.

**Sarebbe un fallimento, anche se funziona:**
- un paese «tipo Corralejo» con edifici generici ripetuti;
- insegne inventate, sbagliate o illeggibili;
- una qualità sotto la piazza: aspetto di plastica, colori sbagliati, luce piatta;
- un pianeta che cambia o peggiora;
- un gioco che scatta, che carica per minuti o in cui i pezzi compaiono a vista.

## 5. Vincoli

- **A porzioni** (regola di Daniele): ogni porzione finita si mostra con immagini del motore vero accanto ai fotogrammi del video. Poi ci si ferma ad aspettare il suo via. Ogni porzione approvata si salva a parte, così si può tornare indietro.
- **Nessuna scadenza** (decisione di Daniele del 10/12): si segue l'ordine del video e si punta alla qualità.
- **Stessa pipeline**: Blender 5.3 da riga di comando, toolkit `olw`, cottura per vertice, esportatore GLB, `compress.mjs`, KTX2. Stessa resa nel browser.
- **Solo risorse gratis e libere**:
  - texture e modelli CC0, font con licenza libera;
  - dati OSM (licenza ODbL);
  - ortofoto e quote ufficiali spagnole (CC BY).

  Tutto annotato in `ASSET_MANIFEST.md`.
- **Il repository GitHub è pubblico** (verificato il 10/12):
  - finché resta pubblico, niente del nuovo Corralejo va in git: dati, fotogrammi, atlanti delle insegne, glb. Le cartelle vanno in `.gitignore`, e anche il video;
  - se Daniele lo rende privato, si possono versionare sorgenti e dati, mai il video.
- **Fotogrammi e ricerche** stanno in `D:\3dGioia\storyboard\riferimenti\luoghi\corralejo\video_tour\`, fuori dal repository.
- **Prestazioni** *(scelta di Claude)*:
  - almeno 100 fps a 1600 × 900 sulla RTX 4080 SUPER, camminando lungo tutto il percorso;
  - Gioia può muoversi entro 10 s dall'apertura della pagina;
  - niente pezzi che compaiono a meno di 150 m;
  - sul disco al massimo circa 1 GB: resta sul PC, non va su internet.

---

## 6. Come si costruisce

### 6.1 Pagina a parte, stesso motore *(scelta di Claude)*

| Alternativa | Perché sì o no |
| --- | --- |
| Dentro la pagina del pianeta, con un interruttore | Scartata: tocca il codice del mondo approvato in molti punti |
| Un secondo pianeta con raggio enorme | Scartata: con raggi di migliaia di km i numeri del motore perdono precisione, e con raggi piccoli la curvatura si vede |
| **Pagina separata nello stesso progetto** | **Scelta**. `corralejo.html` più `src/places/corralejo/`, con la sua scena |

La pagina separata riusa materiali, shader, Gioia con le sue animazioni, il controllo del personaggio, la camera e l'audio.

Il motore è scritto per il pianeta: il «su» viene da `upAt()` e da `normalize(vWP)` negli shader, e il raggio R compare in camera, nebbia e audio. Per questo serve una **modalità piana**, scelta all'avvio della pagina: il «su» è fisso a +Y, le carte locali sono piane e la nebbia dipende dalla distanza. Nella pagina del pianeta la modalità piana non è mai attiva, quindi lì il comportamento non cambia.

### 6.2 Dati

| Fonte | A cosa serve |
| --- | --- |
| OpenStreetMap | vie, sagome degli edifici, nomi dei negozi. Già scaricato per l'analisi; si riscarica per il lavoro |
| Ortofoto PNOA (25 cm) e quote ufficiali (MDT o LiDAR) | posizione esatta di marciapiedi, aiuole, palme, spiaggia, scogli; pendenza dell'avenida. Si scarica solo l'area, **chiedendo prima a Daniele** con nome, fonte e peso |
| Video | un fotogramma ogni 2 s circa lungo il percorso, più fotogrammi mirati per le insegne. Il ritorno serve per i lati opposti |
| Street View | solo dove il video non arriva: Calle Geranio, lati e retri. Autorizzato da Daniele il 3/12, cercando solo i nomi delle vie |

### 6.3 Catalogo del posto

Ogni elemento è una scheda in file di dati divisi per tassello: edificio, insegna, oggetto, pianta.

Un edificio, per esempio, ha:
- sagoma, piani e altezze;
- campate, balconi e colori;
- vetrine e insegne (testo, font, colori, misure, posizione);
- tende, oggetti attaccati;
- i minuti del video in cui si vede.

**I generatori costruiscono da queste schede**, aggiungendo a `town` e `arch` la variante canaria e i moduli nuovi. Niente si modella a mano nell'interfaccia di Blender.

Le schede si compilano guardando i fotogrammi, e ognuna cita i suoi.

### 6.4 Tasselli

- Il corridoio si divide in tasselli di circa 120 m.
- Ogni tassello si costruisce, si cuoce e si esporta da solo in `public/places/corralejo/`, con i collisori e la sua parte trasparente.
- Per la distanza ci sono anche:
  - una versione lontana leggera, a blocchi con i colori cotti;
  - le sagome dell'orizzonte.
- I tasselli si caricano in base alla distanza da Gioia.

### 6.5 Luce

- La luce si cuoce per vertice con il sole di mezzogiorno.
- Il sole in tempo reale fa le ombre vicine.
- Per i tasselli lontani le ombre del sole si cuociono (oppure si usano ombre a cascata), così non ci sono stacchi tra zone illuminate e zone in ombra.
- Si aggiunge l'atmosfera «mezzogiorno» (cielo e colore del sole) accanto a quelle che ci sono. Le atmosfere della piazza non cambiano.

### 6.6 Confronto con il video

**Strumento**: riceve un elenco di minuto e secondo, posizione, direzione e ampiezza della vista. Restituisce le immagini affiancate, fotogramma del video e scatto del gioco, a 1600 × 900. Si fa circa uno scatto ogni 20 s di video in ogni porzione.

**«Uguale» vuol dire:**
- gli stessi edifici e piani, negli stessi posti;
- le stesse insegne: testo, colori, impaginazione;
- gli stessi pavimenti e la stessa segnaletica;
- palme, lampioni e panchine negli stessi punti;
- lo stesso mare e lo stesso orizzonte.

**Tolleranze**: posizioni entro circa 0,5 m, altezze entro circa il 10 %. **Giudice finale: Daniele.**

---

## 7. Porzioni

Dopo ognuna ci si ferma ad aspettare il via.

| # | Porzione | Minuti | Cosa si mostra |
| --- | --- | --- | --- |
| G0 | **Base**: pagina a parte in modalità piana, Gioia che cammina, arrivo in aereo, mare e cielo di mezzogiorno, tutto il corridoio in blocchi grigi in scala vera dai dati OSM, strumento di confronto | — | 8–10 confronti blocchi/video, per controllare scala, punti di vista e prospettiva |
| G1 | **Esempio**: angolo Ale-Hop / supermercato e primi 60 m della via verso il mare, alla qualità finale | 4:25–5:45 | confronti affiancati a mezzogiorno e all'ora blu. **Qui si approva l'aspetto del posto** |
| G2 | Avenida all'andata | 0:05–4:25 | confronti |
| G3 | Via verso il mare e spiaggia Waikiki | 5:45–9:30 | confronti |
| G4 | Lungomare fino alle lettere CORRALEJO | 9:30–17:45 | confronti |
| G5 | El Pescador, Plaza Félix Estévez, paese vecchio, Calle la Iglesia con Tapas Oscar | 17:45–24:05 | confronti |
| G6 | Porto vecchio, molo, ufficio turistico, verso il porto turistico | 24:05–33:20 | confronti |
| G7 | Avenida verso sud fino alla rotonda | circa 62:00–75:30 | confronti |
| G8 | Casa loro: Calle Geranio e vie fino all'avenida (decisa da Daniele il 10/12) | Street View | confronti con Street View |
| G9 | **Integrazione**: zone, sedute, ricordi segnaposto, audio, giro completo, prestazioni | — | giro a piedi dall'inizio alla fine e misure |

## 8. Rischi

| Rischio | Cosa si fa |
| --- | --- |
| Tanto lavoro: centinaia di facciate e insegne | catalogo, generatori, porzioni piccole; subagenti per insegne, oggetti e piante su file separati, come per la piazza |
| Video a 1080p con mosso: le scritte piccole non si leggono | fotogrammi vicini nel tempo, ritorno, Street View |
| Sagome OSM imprecise | correzione con ortofoto e video |
| Viste lunghe sull'avenida, troppa geometria | versioni lontane, tasselli, ombre lontane cotte |
| Il pianeta che cambia per errore | pagina separata, modalità piana spenta nel pianeta, confronto foto prima/dopo |
| Repository pubblico | cartelle escluse da git finché non diventa privato |

## 9. Lasciato a chi costruisce

- misure esatte dei tasselli e delle versioni lontane;
- impostazioni di cottura;
- scelta dei font liberi;
- struttura del codice dei generatori e divisione del lavoro tra subagenti;
- come si trovano posizione e direzione della camera dei confronti: a mano dai punti noti, oppure ricostruendo la camminata dai fotogrammi;
- ordine interno del lavoro dentro ogni porzione.
