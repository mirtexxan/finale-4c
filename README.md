# Release Notes finali - 4CTLC

Documento di chiusura compilato insieme in classe.

Obiettivo: raccontare questa "release" in modo concreto, con feature vere, bug fix veri e problemi ancora aperti.

## Nome della versione

Scegliamo un nome per la release finale.

Nome scelto:

> <!-- scrivere qui il nome versione -->

Idee possibili:

- 4CTLC - Final Build
- 4CTLC - Hotfix di giugno
- 4CTLC - Versione quasi stabile
- 4CTLC - Non toccare che va

## Changelog rapido

Tre righe secche su com'e andata.

- 
- 
- 

## Feature aggiunte

Domanda guida: cosa sappiamo fare meglio rispetto a settembre?

- 
- 
- 
- 
- 

Spunti utili:

- debug e lettura errori
- gestione consegne
- collaborazione tecnica
- uso sensato degli strumenti digitali
- autonomia

## Bug fix

Domanda guida: quali errori ricorrenti abbiamo ridotto davvero?

- 
- 
- 
- 
- 

Formato consigliato:

- Bug: ________
- Fix applicata: ________
- Risultato visto: ________

## Bug ancora noti

Problemi ancora aperti, senza filtri.

- 
- 
- 
- 
- 

## Feature future (v5.0)

Cosa serve al "noi" dell'anno prossimo, anche fuori dall'informatica stretta.

- 
- 
- 
- 
- 

## Patch notes classe e docente

Classe - cosa tenere:

> 

Classe - cosa migliorare subito:

> 

Docente - cosa ha funzionato:

> 

Docente - cosa va rifatto meglio:

> 

## Messaggio finale

Una frase collettiva di chiusura release.

> 

## Firma finale

Firma scelta dalla classe:

> 

## Nota tecnica progetto

Avvio locale:

```bash
pip install -r requirements.txt
python app.py
```

- Home release: http://127.0.0.1:5000
- Galleria: http://127.0.0.1:5000/gallery
- Storage note: SQLite (classroom_notes.sqlite3)
- Storage foto: file locali + metadata su SQLite
- Deploy Vercel: supportato, con persistenza temporanea su filesystem serverless
