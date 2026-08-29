# Health Debian

App di monitoraggio in tempo reale per un miniserver Debian, in stile "Prestazioni" di Gestione Attività Win11: dashboard web con grafici live per RAM, CPU, temperatura, rete e disco.

## Metriche monitorate
- RAM libera su RAM totale
- Temperatura CPU
- % impegno CPU
- Velocità di scambio LAN (`enp1s0`)
- Velocità di scambio WiFi (`wlo1`)
- Spazio libero su totale della partizione in uso (`/`)
- Load average (1/5/15 min)
- Swap usato su totale
- Uptime del sistema

## Requisiti
- Debian con `python3` e il modulo `venv` (pacchetto `python3-venv`)
- `lm-sensors` installato e configurato (`sudo apt install lm-sensors && sudo sensors-detect`) per la lettura della temperatura CPU

## Avvio

L'app gira sullo stesso miniserver Debian (con desktop XFCE) e apre la dashboard nel browser predefinito. Al primo avvio crea automaticamente l'ambiente virtuale `.venv` e installa le dipendenze da `requirements.txt`; gli avvii successivi riusano il venv esistente.

### Da terminale
```bash
cd /home/matteo/Documenti/progetti/utility/health-debian
./health_monitor
```
Il browser si apre da solo su **http://127.0.0.1:5000** non appena il server è pronto. Per fermare il monitor: `Ctrl+C` nel terminale.

### Da XFCE (senza terminale)
È incluso il launcher `health-monitor.desktop`. Due modi per usarlo:

1. **Doppio click dal file manager (Thunar)**: apri la cartella del progetto, doppio click su `health-monitor.desktop` → scegli "Esegui" (al primo avvio Thunar potrebbe chiedere conferma di fiducia sul file, essendo eseguibile).
2. **Voce nel menu Applicazioni**: copia il launcher nel menu utente ed apparirà tra le applicazioni di sistema:
   ```bash
   cp health-monitor.desktop ~/.local/share/applications/
   ```
   Dopo la copia troverai "Health Debian Monitor" nel menu XFCE (categoria Sistema).

In entrambi i casi si apre un terminale con i log del server e il browser con la dashboard; chiudere il terminale ferma il monitor.

Se in futuro sposti la cartella del progetto, aggiorna i percorsi `Exec=` e `Path=` dentro `health-monitor.desktop` di conseguenza.

La dashboard è raggiungibile solo su **http://127.0.0.1:5000** (bind su localhost, nessuna autenticazione): se vuoi vederla da un altro PC, apri un tunnel SSH, es. `ssh -L 5000:localhost:5000 utente@miniserver`.

## Architettura
- `app/server.py` — server Flask, espone `/` (dashboard) e `/api/stats` (JSON con le metriche correnti)
- `app/metrics.py` — raccolta metriche con `psutil` (fallback su `sensors` per la temperatura)
- `app/static/` — frontend HTML/CSS/JS con grafici live (Chart.js, vendorizzato localmente, nessuna dipendenza da CDN)
- `health_monitor` — script di avvio: crea/usa `.venv`, installa le dipendenze, lancia il server e apre il browser
- `health-monitor.desktop` — launcher per il menu Applicazioni/file manager di XFCE

Il frontend interroga `/api/stats` ogni secondo e aggiorna 9 grafici a finestra scorrevole (ultimi 60 campioni); l'uptime è mostrato come testo, senza grafico.
