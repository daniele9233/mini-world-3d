# Corralejo — scelte d'arte

Stesso stile della piazza approvata (realismo stilizzato, luce cotta per vertice, sole in tempo reale). Qui sono annotate solo le differenze per Corralejo, ricavate dai riferimenti 03, 04 e 10 (`riferimenti/luoghi/corralejo/`, solo da guardare).

## Tavolozza (P3, lungomare)

| Elemento | Colore / materiale | Da dove |
| --- | --- | --- |
| Muri | calce bianca `WHITEWASH` (#f8f7f3), texture generata a basso contrasto, niente intonaco scrostato e niente zoccolo blu | 04, 10 |
| Infissi, porte, fascia del primo piano, ringhiere | blu cobalto #1d57b8 / #1a4592 (`PAINTMETAL`, `WOODPAINT`) | 03, 04, 10 |
| Ringhiera del lungomare | pilastrini bianchi squadrati con la testa smussata, due correnti blu piatti | 04, 10 |
| Rampa per la spiaggia | corpo bianco, piano di calpestio dipinto di blu | 10 |
| Pavimento del lungomare | lastre grigio scuro (#747371) a giunti dritti | 04 |
| Sabbia | dorata chiara (#e8cc92), bagnata più scura verso l'acqua, linea di alghe sottile | 03 |
| Scogli | lastre di lava basse, a gradini e frastagliate, e qualche masso | 03, 04 |
| Acqua bassa | `SHALLOW`, turchese sulla sabbia | 03 |
| Lampioni | palo alto blu con globo bianco a uovo | 04, 10 |
| Barca | piccola barca a remi bianca con bordo blu e fondo rosso scuro, tirata in secca | 04 |
| Tetti | piani con parapetto, serbatoio dell'acqua, ringhierina a tubo | 03, 10 |

## Case di tutto il paese (11/12/2026)

Passaggio finale di coerenza col video (`olw/canario.py`): `canario(stile)` trasforma lo stile di una casa di `town.building` e tiene i suoi colori.

| Elemento | Prima | Adesso |
| --- | --- | --- |
| Muri | intonaco scrostato (`PLASTER` con la maschera dello scrostato) | calce bianca pulita: `WHITEWASH` (calce stesa a mano) per le case vecchie del porto, `RENDER` (intonaco liscio) per i palazzi nuovi |
| Cornici di finestre e porte, davanzali, fasce dei piani, archi | travertino (`STONE`) a conci | dipinte (`RENDER`), lisce, senza conci né chiave |
| Spigoli | cantonali di pietra | niente cantonali |
| Finestre | persiane alla toscana aperte | infissi blu o verdi; sui palazzi nuovi tapparelle di alluminio abbassate a metà (`arch.roller_blind`) |
| Balconi | lastra di pietra con mensole, ringhiera di ferro bombata | lastra dipinta senza mensole, ringhiera dritta del colore degli infissi |
| Zoccolo | pietra | dipinto (colore degli infissi smorzato) o di pietra lavica (`LAVA`) |
| Gradino delle porte | pietra | pietra lavica |

Le regole predefinite di `town.py` e `arch.py` restano quelle della piazza: le chiavi nuove sono facoltative e le passa solo Corralejo (`blender/tests/test_canario.py` lo controlla). Restano come sono, perché vengono dai riferimenti: la facciata di Tapas Oscar, la casa col balcone canario accanto, l'ulivo nel vaso bianco all'angolo Ale-Hop, i ficus potati dell'avenida.

## Vie di casa (11/12/2026)

Dalla mappa colorata di Daniele e dalle foto di Street View (fuori dal repository).

- **Parcheggio davanti a casa**: terra battuta (`GRAVEL`), rete verde su pali, paletti verdi con due fasce bianche sul bordo di C. Geraneo, muretti bianchi; auto di `roma_vehicles.roman_car` parcheggiate col muso verso la rete e in fila lungo il parapetto. Le auto stanno solo qui.
- **Muri**: a sud di C. Anzuelo muro bianco con celosia di cotto e pilastri; sopra la costa parapetto bianco su zoccolo di pietra lavica.
- **Lampioni**: neri con la testa a piramide rovesciata di vetro su Anzuelo ed Elcano; le lanterne classiche della bozza su Geraneo e Palangre.
- **Isolato di casa**: palazzi canari di `nord_p8.casa` (beige, bianco con zoccolo rosso, bianco con zoccolo scuro e griglie blu, ocra, giallo con tapparelle, bianco con negozio di vetro all'angolo), 20 cm tra un palazzo e l'altro come in P6.
- **Cantiere**: cemento grezzo, blocchi, ponteggi con reti verdi, guscio giallo con telo giallo sul tetto, gru arancione con la luce rossa in cima; nessun marchio né scritta (lo striscione è blu e vuoto).

## Anzuelo, supermercato e vietta (11/12/2026 sera)

Dalle foto di Daniele dell'11/12 sera (fuori dal repository).

- **Supermercato HiperDino** attaccato ad Ale-Hop, senza strada in mezzo: bianco con fascia gialla e scritta rossa SUPERMARKET; logo con un dinosauro geometrico nostro (non copiato), «HiperDino» verde scuro e «Express» rosso; grande sull'avenida e sul vialetto della via al mare.
- **C. Anzuelo, lato nord**: all'angolo dell'avenida la gioielleria con le tende a botte beige JEWELLERS e la targa CALLE ANZUELO; La Menara di pietra marrone (`BLOCKS`) con l'arco a ferro di cavallo in conci crema e rosso mattone dentro l'alfiz crema, l'insegna rossa e la torre dell'orologio crema con quattro quadranti e il tetto a piramide in due colori; il palazzo beige anni '70 col piano terra arancione dietro i portici di pietra lavica (sucré, Santa Ana) e i balconi spigolosi di pietra grigia.
- **C. Anzuelo, lato sud** (sul pendio verso le dune, quindi terrazze con gradini): La Mamma con la terrazza dietro muretti di lava e bianchi con ringhiera bianca, cancello bianco e stendardi su pali; Komodo sotto la pergola bianca con gli stender di vestiti; la pizzeria arancione con ombrelloni bianchi e aloe nei vasi di cotto; il cartello Citrus su palo; palme e lampioni neri.
- **Vietta di casa**: a destra il primo palazzo col portone su tre gradini di pietra (17 cm l'uno), poi il cortile con due auto, in fondo il loro palazzo bianco con infissi verdi, portone su tre gradini e lanterna; la vietta la chiude il palazzo bianco d'angolo. Le auto stanno solo nel parcheggio di Geraneo e nel cortile della vietta.

## Via al mare e parchetto (11/12/2026)

Dalle foto 24, 34 e 37–40 di Daniele (fuori dal repository).

- **Via al mare** di nuovo aperta tra Ale-Hop e il supermercato; il supermercato sta sull'angolo nord della via (casa P5 sud1): piano alto bianco liscio senza finestre con una linea di rientro, fascia gialla che gira sui due lati, sulla via il logo grande su un cassonetto giallo e SUPERMARKET sopra due vetrine (manifesti Snacks Corner e FRESH CUT) e un tratto di muro bianco in fondo; sull'avenida SUPERMARKET vicino all'angolo, il logo in fondo, la tenda grigio scuro sull'ingresso e due tavolini con la tovaglia bianca.
- **Parchetto a sud di C. Anzuelo**: aiuola rialzata di picón nero (il terreno lì sale a mezzo metro) dentro un bordo di sassi di lava scura e ocra su un muro a secco di lava; palme canarie, alberi tondi, agavi, aloe, cardoni (euforbie colonnari), balancón, uvilla e aulaga. Parco giochi a est: steccato a sei colori con le punte tonde su traversi bianchi, pavimento di gomma verde, tre gradini di pietra, altalena verde con la trave rossa, torretta di legno col tetto rosso e lo scivolo giallo, due molle, due panchine e il cestino. In fondo il muro bianco con la grata di cotto; marciapiede di quadrotte beige; lampioni neri a piramide rovesciata.

## Don Pepe, C. Anzuelo chiusa, vietta lunga (11/12/2026, notte)

Dalle segnalazioni di Daniele nel gioco e dalle sue foto 35, 36, 41 e 42 (fuori dal repository).

- **Don Pepe** (la steak house, non una pizzeria): un piano, pareti bianche, vetrata con telai arancioni e gialli, fascia nera con STEAK HOUSE in maiuscole bianche e «Don Pepe» corsivo arancione bordato di rosso; cactus colonnari in fioriere di mattoni rossi, tavoli quadrati rossi con sedie bianche di plastica, ombrelloni bianchi senza marchi, paletti d'acciaio sul bordo, cancello scuro all'estremità ovest. Il terreno sotto sale fino a 0,56 m verso le dune: la sala sta a 0,62 m, uno scalino sopra la terrazza, e la stanza dietro la vetrata è profonda 2,45 m (chiave facoltativa `room_d` di `town.shopfront`, 3,0 per gli altri negozi), così la pendenza non si vede attraverso il vetro.
- **Lato sud di C. Anzuelo chiuso**: nessuna palma né passaggio tra il parchetto, La Mamma, Komodo e Don Pepe. Muro di blocchi bianchi traforati su zoccolo di mattoni marroni con pilastro bianco a palla; La Mamma arriva a Komodo e un muretto bianco chiude il cortiletto; tra Komodo e Don Pepe il blocco bianco dei contatori (quattro sportelli bianchi, porta di metallo scura, cinque condizionatori sul tetto) col palo Citrus davanti, senza il marchio della birra.
- **Vietta di casa** 5,9 × 31,2 m lastricata di pietra: a sud l'angolo su Geraneo, il primo palazzo (bozza), il parcheggio della vietta con due auto contro il muro arancione (15 m), due palazzi stretti con negozi su Anzuelo, in fondo a destra il loro palazzo bianco con infissi verdi; a nord il muro curvo e la palazzina gialla (bozza), due palazzi e la casa gialla su Palangre; la chiude il palazzo bianco d'angolo su Elcano. Cinque lanterne nere.

## Insegne

Le insegne vere restano (decisione di Daniele del 3/12): si rifanno da codice con un font libero (`olw/signs.py`), mai prese dalle foto. I cartelloni con foto di persone vere diventano manifesti generici.

## Cose da non fare

- Non usare i riferimenti come texture né pubblicarli.
- Non cambiare la piazza né i moduli condivisi in modo non compatibile (`town.py` e `arch.py` hanno solo aggiunte: tetto piano, calce che usa i colori dell'intonaco, chiavi facoltative dello stile canario, tapparelle).
- Niente persone. Palme e ombrelloni solo dove le foto li mostrano.
- Auto solo nel parcheggio davanti a casa e nel cortile della vietta (chiesto da Daniele l'11/12), mai per strada.
