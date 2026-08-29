# Health Debian

App di monitoraggio in tempo reale per un miniserver Debian, in stile "Prestazioni" di Gestione Attività Win11: dashboard web con grafici live per RAM, CPU, temperatura, rete e disco.

## Metriche monitorate
- RAM libera su RAM totale
- Temperatura CPU
- % impegno CPU
- Velocità di scambio LAN (`enp1s0`)
- Velocità di scambio WiFi (`wlo1`)
- Spazio libero su totale della partizione in uso (`/`)

## Requisiti
- Debian con `python3` e il modulo `venv` (pacchetto `python3-venv`)
- `lm-sensors` installato e configurato (`sudo apt install lm-sensors && sudo sensors-detect`) per la lettura della temperatura CPU

## Avvio
```bash
./health_monitor
```
Il primo avvio crea automaticamente l'ambiente virtuale `.venv` e installa le dipendenze da `requirements.txt`. Gli avvii successivi riusano il venv esistente.

La dashboard è raggiungibile su **http://127.0.0.1:5000** (solo localhost: se il miniserver è headless, apri un tunnel SSH per raggiungerla da un altro PC, es. `ssh -L 5000:localhost:5000 utente@miniserver`).

## Architettura
- `app/server.py` — server Flask, espone `/` (dashboard) e `/api/stats` (JSON con le metriche correnti)
- `app/metrics.py` — raccolta metriche con `psutil` (fallback su `sensors` per la temperatura)
- `app/static/` — frontend HTML/CSS/JS con grafici live (Chart.js, vendorizzato localmente, nessuna dipendenza da CDN)

Il frontend interroga `/api/stats` ogni secondo e aggiorna 6 grafici a finestra scorrevole (ultimi 60 campioni).
