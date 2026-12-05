@echo off
rem Avvia "Il nostro piccolo mondo" e apre il browser. Chiudi questa finestra per spegnerlo.
cd /d "%~dp0"
set CI=true
start "" http://127.0.0.1:5210/
npm run dev
