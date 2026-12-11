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

## Insegne

Le insegne vere restano (decisione di Daniele del 3/12): si rifanno da codice con un font libero (`olw/signs.py`), mai prese dalle foto. I cartelloni con foto di persone vere diventano manifesti generici.

## Cose da non fare

- Non usare i riferimenti come texture né pubblicarli.
- Non cambiare la piazza né i moduli condivisi in modo non compatibile (`town.py` e `arch.py` hanno solo aggiunte: tetto piano, calce che usa i colori dell'intonaco, chiavi facoltative dello stile canario, tapparelle).
- Niente persone, palme o ombrelloni finché non si decide la porzione che li prevede.
- Auto solo nel parcheggio davanti a casa (chiesto da Daniele l'11/12), mai per strada.
