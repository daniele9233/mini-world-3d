# ART DIRECTION — «Our Little World»

## L'idea in una riga
Un borgo mediterraneo su un pianeta grande quanto un paese (raggio 90 m), visto come un fotogramma di un film d'animazione per adulti:
forme semplificate ed eleganti, materiali, proporzioni e luce credibili. Romantico, mai infantile.

## Riferimenti visivi (nostri, originali)
`assets/references/concept/2_piazza_s9.png` (piazza al tramonto), `6_terza_persona_s9.png` (camera), `7_notte_s9.png` (notte), `3_strada_s9.png`, `5_parco_s9.png`.
Il film d'animazione è un riferimento di qualità e di sensibilità, non di contenuti: nessun personaggio, luogo o oggetto riconoscibile.

## Regole di forma
- Case alte 3-4 piani, larghe 6-9 m, muri spessi 35-45 cm: finestre incassate 16-20 cm, davanzali, cornici in travertino, persiane a stecche vere, ringhiere in ferro battuto.
- Ogni edificio ha un colore e un carattere: ocra, crema, salmone sbiadito, terra di Siena, rosa polvere, bianco caldo; persiane salvia, verde scuro, azzurro polvere, marrone.
- Piccole asimmetrie ovunque: muri ondulati di 2 cm, persiane aperte in modo diverso, vasi e piante diversi.
- Tetti in coppi veri (un modello per coppo), gronde in rame, comignoli, colmi.
- Selciato in pietre vere con giunti, curve concentriche attorno alla fontana, fasce in travertino.

## Regole di materiale
- PBR da texture CC0 rielaborate: colore neutralizzato e tinto per edificio, rumore fotografico ammorbidito (aspetto pittorico ma credibile).
- Intonaco a strati: tinta, intonaco grezzo sotto, mattoni dove manca tutto; colature sotto i davanzali, umidità alla base, sbiaditure.
- Mai colori saturi da giocattolo: verdi oliva/grigi, rossi geranio usati come accento.

## Regole di luce
- Tre atmosfere: **tramonto** (sole basso 27°, caldo, ombre lunghe e morbide, ombre blu-viola), **ora blu** (cielo blu profondo, finestre e lanterne calde),
  **notte** (luna fredda, lanterne e lucine calde, contrasto controllato).
- Luce indiretta calcolata con Cycles e salvata per vertice (cielo, alone del sole, rimbalzo del sole, lampade): si mescolano in tempo reale per cambiare atmosfera.
- Sole diretto in tempo reale con ombre morbide (PCSS), occlusione ambientale (N8AO), bloom leggero, tone mapping AgX, grana fine, vignettatura lieve.

## Camera
Terza persona a 3,4 m, FOV 46°, all'altezza delle spalle; panoramica del pianeta per il titolo; inquadrature cinematografiche per i ricordi.

## Cosa evitare (anti «AI-slop»)
Cubi con tetto a triangolo, alberi cilindro+sfera, figure chibi, sfaccettature visibili, materiali piatti o plastici, texture ripetute, bloom eccessivo,
scritte o insegne, interfacce invadenti.
