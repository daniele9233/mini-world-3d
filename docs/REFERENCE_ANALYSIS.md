# Analisi tecnica di messenger.abeto.co

Sito aperto davvero con Chrome (Playwright, GPU reale) il 1/12/2026. Schermate in `screenshots/reference/`.
Serve solo come riferimento di **meccaniche**: nessun modello, colore, scritta, suono o personaggio viene riusato.

## Caratteristiche tecniche osservate
| Tema | Cosa fa | Cosa ne facciamo |
| --- | --- | --- |
| Geometria | Pianeta molto piccolo, curvo in modo evidente: la strada sparisce dietro l'orizzonte dopo 15-25 m | Pianeta raggio 90 m: curvatura chiara ma edifici credibili |
| Densita' | Strade strette (5-8 m), oggetti ovunque vicino alla camera, l'orizzonte quasi sempre coperto da edifici | Piazza raccolta e vicoli stretti; niente prati vuoti |
| Camera | Terza persona vicina (3-4 m), altezza spalle, FOV ampio, morbida; la camera segue la curvatura | Stessa logica con FOV 42-50 piu' cinematografico, anti-collisione |
| Panoramica | Schermata iniziale: pianeta intero che ruota piano, un solo pulsante | Modalita' 1 «Planet Overview» |
| Transizioni | Tendina di colore tra panoramica e gioco | Volo di camera continuo dallo spazio alla piazza (nessun taglio) |
| Interazioni | Dialoghi in riquadro basso, nome dell'area in basso a sinistra all'arrivo, icone minime | Nome area discreto, tasto E, ricordo a schermo |
| Caricamento | 16,6 MB in 321 richieste: geometrie Draco, texture KTX2, 53 file audio ogg, LUT | GLB meshopt + texture KTX2/WebP, caricamento a tappe |
| Audio | Un ambiente sonoro per zona (citta', spiaggia, foresta...), passi per superficie | Uguale come idea, suoni sintetizzati o CC0 |
| Fluidita' | ~128 fps su RTX 4080 SUPER a 1600x900 | Obiettivo 60 fps stabili con geometria molto piu' ricca |

## Caratteristiche artistiche (NON riprese)
Cel shading piatto con linee nere, palette verde acqua, cielo a macchie grafiche, scritte a blocchi, periferia giapponese.
La nostra direzione e' opposta: realismo stilizzato cinematografico, luce globale calcolata, materiali PBR, piazza italiana al tramonto.
