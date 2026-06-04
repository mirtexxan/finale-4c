# Release Notes finali - 4CTLC

Documento di chiusura compilato insieme in classe.

## Nome della versione

Nome scelto:

> 4CTLC v4.0 - Caldo Torrido Release Giugno 2026

## Changelog rapido

Tre righe secche su com'e andata.

- Quest'anno abbiamo rimediato al disastro dell'anno scorso
- Abbiamo imparato nuovi linguaggi
- Abbiamo imparato a usare consapevolmente l'AI
- Il livello della classe si è alzato

## Feature aggiunte

### Conoscenze

- Python!
- Programmazione ad oggetti
- Programmazione web: HTML e  CSS
- Javascript
- GitHub (ci salva la vita)
- Cenni di SQL
- Un po' di Flask
- Creazione e manutenzione server Minecraft

### Competenze

- Interrogare bene l'AI
- Problem Solving (con l'AI e non solo)
- Creare un videogioco con Pygame
- Usare Google Colab
- Creare un sito dinamico
- Gestire dati
- Lavorare in autonomia senza guida del prof.

## Bug fix

Domanda guida: quali errori ricorrenti abbiamo ridotto davvero?

- Bug: il rapporto umano in classe non funzionava, continui litigi e discussioni
- Fix: ora funziona con il prof.!
- Bug: non avevamo capito nememno cosa fosse una funzione
- Fix: ora le sappiamo anche usare!
- Bug: media bassa, voto limitato al 6, molte insufficienze
- Fix: qualcuno (anonimo) ha finalmente preso una sufficienza *meritata* in informatica
- ...

## Bug ancora noti

Problemi ancora aperti, senza filtri.

- Difficoltà di concentrazione
- Ci sentiamo troppo dipendenti dall'AI
- Facciamo ancora un po' di casino (nota del prof: anche se io non me ne accorgo)
- Eccesso di blackhumor
- (prof.) Il progetto di DroneBot avrei voluto spiegarlo davvero e non solo farvi vedere il codice
- ...

## Feature future (v5.0)

Cosa serve al "noi" dell'anno prossimo, anche fuori dall'informatica stretta.

- Più studio, maturità e concentrazione
- Imparare non solo ad usarla, ma a programmare l'AI
- Un altro prof. come il Musci :'(
- - Incremento dell'aura
- ... 

## Patch notes classe e docente

Classe - cosa tenere:

> La classe ha un grandissimo intuito, istinto e curiosità per questa materia. Spero che lo manterrete nel futuro anche quando magari la materia sembra più noiosa perché se anche il prof. di turno non ve la rende interessante, potete rendervela interessante anche da soli dato che ne avete le capacità!

Classe - cosa migliorare subito:

> Il comportamento! Farsi trovare con le pile di sedie accatastate, o in generale con comportamenti immaturi abbassa la considerazione che altri docenti hanno di voi, e questa cosa mi dispiace molto. Sono convinto che l'età porterà giudizio, come a tutti, ma non fatevi giudicare male quando non lo meritereste. PS Assicuratevi che le battute di black humor siano fatte in contesti ADEGUATI

Docente - cosa ha funzionato:

> Il rapporto con la classe: l'ambiente semi-informale e leggero non pesante. Il modo di spiegare chiaro. In particolare il modo di far apprendere alla classe che si fonde al modi di porsi.

Docente - cosa va rifatto meglio:

> Avremmo voluto approfondire meglio SQL perché non c'è stato tempo.
> Alcune lezioni specialmente di teoria sono state troppo dense. Anche se non siamo in lab, servirebbe consolidare subito.

## Messaggio finale

Una frase collettiva di chiusura release.

> (il prof.) Mi dispiace tanto non avervi come classe l'anno prossimo, ma sappiate che in qualunque momento potete venirmi a cercare per un suggerimento, o anche solo per un saluto. Mi piacerebbe sapere come andrà l'anno prossimo e quindi tenetemi informato ogni tanto :)
> (la classe) Ringraziamo il prof. per essere stato comprensivo con noi e averci accompagnato in gita e per l'entusiasmo contagioso nella materia che spiega!

## Firma finale

Firma scelta dalla classe:

> Abbasso la squola w qubit

## Nota tecnica progetto

Avvio locale:

```bash
pip install -r requirements.txt
python app.py
```

- Home release: http://127.0.0.1:5000
- Galleria: http://127.0.0.1:5000/gallery
- Storage note: Vercel Blob, una nota = un blob JSON
- Storage foto: immagine pubblica + metadata JSON su Blob
- Deploy Vercel: supportato, persistenza su Blob anche senza filesystem locale
- Locale: copia `.env.example` in `.env` e inserisci `BLOB_READ_WRITE_TOKEN` oppure `VERCEL_BLOB_READ_WRITE_TOKEN`
- Token: lo generi dal tuo store Vercel Blob nel dashboard Vercel, poi lo incolli nella variabile env
