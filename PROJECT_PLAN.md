# PROJECT PLAN

| # | Fase | Stato |
| --- | --- | --- |
| 0 | Audit ambiente, Blender MCP (addon aggiornato, prova reale), skill Blender, dipendenze npm con lockfile | fatto |
| 1 | Studio di blender-mcp, ecctrl, rapier, tiny-planet, react-three-fiber; analisi di messenger.abeto.co | fatto (`docs/REFERENCE_ANALYSIS.md`) |
| 2 | Concept art originali (7, locali) e direzione artistica | fatto (`ART_DIRECTION.md`) |
| 3 | Pianeta R 90 m, gravità sferica, controller | fatto (controller proprio su Rapier: Ecctrl non regge il passo fisso, misure in `reports/controllers.json`) |
| 4 | **Vertical slice: la piazza** — 10 edifici + seconda fila, chiesetta, campanile, fontana, 4 strade, selciato vero, arredo, vegetazione, luci | fatto |
| 5 | Luce: Cycles cotta per vertice in 4 termini + sole in tempo reale con PCSS, sonde per oggetti mobili, 3 atmosfere | fatto |
| 6 | Avatar approvato + 16 animazioni con IK | fatto |
| 7 | Motore R3F: fisica, camera a 3 modi, storia (ricordi JSON), audio sintetizzato, preset qualità, salvataggio | fatto |
| 8 | Ottimizzazione: meshopt, KTX2, istanze, culling, DPR adattivo | fatto, da rifinire (peso totale) |
| 9 | Test Playwright, benchmark, video | vedi `PERFORMANCE_REPORT.md`, `QUALITY_REPORT.md` |
| 10 | **Ok di Daniele sulla piazza** | **fatto il 3/12** («è superbo»): stile e struttura approvati, non cambiarli senza chiedere. Saltati per sua scelta: benchmark completo, video, relazioni, luce di Gioia dalle sonde |
| 11 | **Prossima area: Corralejo intera** (Calle Geranio, Av. Ntra. Sra. del Carmen, Tapas Oscar, Av. Marítima, dune) a porzioni P0–P7. Master prompt: `docs/PROMPT_CORRALEJO.md` (nota 6/12: niente Lobos e niente Lanzarote per scelta di Daniele) | **P0, P1, P2, P3, P4, P5, P6 approvate**; P7 (Calle Geranio + integrazione finale) in corso |
| 11b | Posti riservati sul pianeta: centro commerciale, pizzeria dove si sono innamorati, altre 2 scene | più avanti |
| 12b | Altre aree (casa, lungomare, parco, stazione, luogo finale) | dopo Corralejo, su richiesta |
| 12 | Testi veri dei ricordi, canzone, sito che ospita il mondo | servono da Daniele |

Regola del progetto: lo stile si approva su un esempio fatto nel motore vero (la piazza) prima di costruire il resto.
