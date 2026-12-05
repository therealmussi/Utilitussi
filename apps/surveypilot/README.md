# SurveyPilot · Mac Edition (v0.1)

> App repository di **[Utilitussi](../../README.md)** · `apps/surveypilot`

Piccolo centro di controllo locale per le attività remunerative online: traccia guadagni, punti, tempo e obiettivi giornalieri per **AttaPoll** e **MultiPolls**. Tutti i dati restano sul tuo Mac in un database SQLite — nessuna credenziale inviata a servizi esterni.

![Dashboard SurveyPilot](docs/dashboard-preview.png)

## Conformità ai termini di servizio

SurveyPilot **non** fa scraping, non clicca, non compila e non invia sondaggi. AttaPoll vieta script automatizzati ed emulatori; MultiPolls vieta l'uso di sistemi automatizzati e di contenuti generati con AI. L'app automatizza solo il lavoro circostante: registrazione, statistiche, obiettivi e promemoria. Tutto l'inserimento è manuale.

## Requisiti

- macOS 12+ (Apple Silicon o Intel)
- Python 3.10+

## Struttura

```
apps/surveypilot/
  main.py               avvio app
  requirements.txt
  surveypilot/
    db.py               SQLite: piattaforme, voci, impostazioni
    stats.py            totali giornalieri, saldo, €/h, trend 7 giorni
    notify.py           notifiche macOS native (osascript)
    ui/main_window.py   dashboard
    ui/dialogs.py       inserimento attività + impostazioni
  tests/test_smoke.py   smoke test headless
```

## Installazione e avvio

```bash
cd surveypilot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Test

```bash
python tests/test_smoke.py   # smoke test headless (offscreen), nessun display richiesto
```

## Funzionalità (v0.1)

- **Dashboard** con panoramica giornaliera: AttaPoll in € (obiettivo 5 €/giorno configurabile), MultiPolls in punti con conversione in € configurabile
- **Earnings Tracker**: registrazione manuale di sondaggi, bonus e riscatti
- **Time Tracker**: minuti per attività e rendimento orario medio (€/h)
- **Survey History**: ultime 10 attività con dettaglio
- **Daily Goals**: barra di avanzamento verso l'obiettivo giornaliero
- **Statistiche 7 giorni**: mini-grafico testuale del trend settimanale
- **Notifiche macOS**: conferme via `osascript` (nessuna dipendenza esterna)

## Dove sono i dati

- macOS: `~/Library/Application Support/SurveyPilot/surveypilot.db`
- Altri sistemi: `~/.local/share/SurveyPilot/surveypilot.db`

Per usare un database di prova: `SURVEYPILOT_DB=/tmp/test.db python main.py`

## Roadmap

1. **v0.1 · Fondamenta** ✅ — App Mac, dashboard, SQLite, registrazione manuale
2. **v0.2 · Monitoraggio** — organizzazione di notifiche e inviti ricevuti tramite i canali autorizzati delle piattaforme (es. import delle email di invito MultiPolls)
3. **v0.3 · Ottimizzazione** — grafici Matplotlib, classificazione delle opportunità, rendimento per piattaforma
4. **v1.0 · Background** — avvio automatico (macOS Launch Agent), notifiche di sistema, funzionamento in background

> Nota: il monitoraggio automatico userà esclusivamente canali autorizzati (email di invito, notifiche ufficiali). Nessuno scraping delle piattaforme.
