# SurveyPilot · Web (Chrome)

> App repository di **[Utilitussi](../../README.md)** · `apps/surveypilot-web`
> Versione browser della [SurveyPilot Mac app](../surveypilot/README.md) — nessuna installazione.

La stessa dashboard di SurveyPilot, ma come singola pagina HTML che funziona in Chrome (e in qualsiasi browser moderno): traccia guadagni **AttaPoll** (€) e **MultiPolls** (punti), obiettivo giornaliero, rendimento orario, storico attività e trend degli ultimi 7 giorni.

## Come si usa

**Opzione 1 — file locale (subito):**
1. Scarica la cartella `apps/surveypilot-web/` (o il [repo ZIP](https://github.com/therealmussi/Utilitussi/archive/refs/heads/main.zip))
2. Apri `index.html` con doppio clic: si apre in Chrome

**Opzione 2 — hosting statico:** la pagina è un singolo file senza build né backend: può essere servita da Vercel, GitHub Pages o qualsiasi web server, così come le altre app del repository.

I dati sono salvati nel **localStorage del browser** (restano sul dispositivo) e sono esportabili in JSON con il pulsante «Esporta».

## Funzionalità

| Modulo | Cosa fa |
| --- | --- |
| Panoramica giornaliera | AttaPoll in € vs obiettivo (5 € configurabile), MultiPolls in punti con equivalente € (tasso configurabile) |
| Earnings Tracker | Registrazione manuale di sondaggi, bonus e riscatti |
| Time Tracker | Minuti per attività e rendimento orario medio (€/h) |
| Survey History | Ultime 10 attività, eliminabili singolarmente |
| Daily Goals | Barra di avanzamento verso l'obiettivo giornaliero |
| Trend 7 giorni | Mini-grafico a barre del rendimento settimanale |
| Esporta | Backup JSON di tutte le voci e impostazioni |

## Conformità ai termini di servizio

Nessuno scraping, nessun click automatico, nessuna risposta automatica: l'inserimento è completamente manuale, come richiedono i termini di AttaPoll e MultiPolls. L'app automatizza solo la contabilità e le statistiche.
