# Debian Health Monitoring
Ho bisogno di un app che grafici lo stato del miniserver (tipo Prestazioni di Gestione Attività su Win11)

## Valori da monitorare
- RAM libera su RAM totale
- temperatura CPU
- % impegno CPU su CPU totale
- velocità scambio LAN
- velocità scambio WiFi
- spazio HDD libero su totale (partizione in uso)
- load average (1/5/15 min)
- swap usato su totale
- uptime del sistema

## Linguaggio di programmazione
- a scelta fra python, php, HTML/CSS/JS

## Output
- aggiornamento *CLAUDE.md*
- creazione file *README.md*
- .gitignore
- applicazione *helath_monitor* da lanciare

## Ambiente virtuale
Se devi installare package (es: python) usa un ambiente virtuale .venv

## Github
repository: https://github.com/volpegiocosa-rgb/health-debian.git

## Implementazione
- **Stack scelto**: backend Python (Flask) + frontend HTML/CSS/JS con grafici Chart.js (vendorizzato localmente, no CDN).
- **Raccolta metriche**: libreria `psutil` per RAM/CPU/disco/rete; comando `sensors` (lm-sensors) come fallback per la temperatura CPU.
- **Comunicazione**: il frontend fa polling di `GET /api/stats` ogni secondo; il backend risponde con un JSON contenente tutte le metriche correnti.
- **Interfacce di rete monitorate**: `enp1s0` (LAN), `wlo1` (WiFi) — da adattare in `app/metrics.py` se cambiano sul miniserver.
- **Binding di rete**: server Flask su `127.0.0.1:5000` (solo localhost, nessuna autenticazione).
- **Struttura**:
  - `app/server.py` — route Flask (`/`, `/api/stats`)
  - `app/metrics.py` — funzioni di raccolta metriche
  - `app/static/` — dashboard (`index.html`, `style.css`, `app.js`, `chart.min.js`)
  - `health_monitor` — script di avvio (crea/usa `.venv`, installa `requirements.txt`, lancia il server, apre il browser)
  - `health-monitor.desktop` — launcher XFCE (menu Applicazioni o doppio click da Thunar), pensato per l'uso diretto sul miniserver desktop
- **Avvio**: `./health_monitor` da terminale, oppure `health-monitor.desktop` da XFCE (percorsi assoluti al progetto, da aggiornare se la cartella viene spostata)