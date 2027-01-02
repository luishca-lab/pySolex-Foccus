# pySolex-Foccus
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25307562.svg)](https://doi.org/10.5281/zenodo.25307562)

[English](README.md) · [Français](README.fr.md) · **Italiano** · [Português](README.pt-BR.md)

<img src="pySolex_Foccus.png" width="128" alt="pySolex-Foccus icon">

Assistente di **messa a fuoco e allineamento** per lo spettroeliografo **Sol'Ex**, in forma di script per **SharpCap**
(IronPython). La finestra è disponibile in **inglese, francese, italiano e portoghese** (scelta della lingua nella finestra).

<img src="window_it.png" width="850" alt="Finestra di pySolex-Foccus">

*Finestra disegnata con dati simulati.*

Lo script cattura fotogrammi dalla visione dal vivo e li misura mentre ruoti la messa a fuoco:

| Misura | Che cosa indica |
|---|---|
| Larghezza delle righe spettrali (asse spettrale) | fuoco dell'obiettivo della camera |
| Larghezza delle tracce di polvere sulla fenditura (asse della fenditura) | fuoco del collimatore e astigmatismo |
| Larghezza del lembo solare (lembo al centro della fenditura) | fuoco del telescopio |
| Spessore dell'immagine della fenditura all'ordine 0 | fuoco della camera senza la dispersione del reticolo |

I risultati sono mostrati in grafici e **curve a V** (larghezza × tempo): il minimo di ogni curva è il fuoco migliore.
Una diagnosi in testo indica che cosa regolare.

## Requisiti
- SharpCap 4.x **Pro** (script)
- Camera monocromatica compatibile con SharpCap (provato con una QHY183M)

## Installazione
> **⬇ Scarica:** apri [pySolex_Foccus.py](https://github.com/luishca-lab/pySolex-Foccus/blob/main/pySolex_Foccus.py) e clicca sull'icona **Download raw file** (freccia verso il basso, in alto a destra).

1. Scarica `pySolex_Foccus.py` (link qui sopra). L'icona è incorporata.
2. In SharpCap: menu **Scripting → Run Script…** e scegli il file. **La finestra si apre da sola.**
3. Un pulsante **pySolex-Foccus** viene aggiunto anche alla barra di SharpCap, per riaprire la finestra. Se non lo vedi, cerca
   dietro la piccola freccia alla fine della barra.
   Per caricare lo script ogni volta: impostazioni di SharpCap, **Startup Scripts** (togli la spunta da *Apri questa finestra
   all'avvio dello script* se vuoi solo il pulsante).

## Uso rapido
> Non guardare mai il Sole attraverso il telescopio o un cercatore senza filtro.

**Prima di iniziare**
- **ROI:** più alta di quella per le riprese (circa 240 righe in bin 1), per includere righe sottili.
- **Posa:** più breve di quella per le riprese. Il continuo non deve saturare.
- **Focali:** inserisci quelle del collimatore, dell'obiettivo della camera e del telescopio. Vengono ricordate.

1. Sole fermo sulla fenditura, riga Hα al centro della ROI. Clicca su **▶ Avvia**.
2. Clicca su **Azzera storico** e ruota lentamente il **fuoco della camera** passando per il punto migliore: il minimo della
   curva blu è il fuoco.
3. Se i minimi delle righe (blu) e della polvere (arancione) non coincidono, regola il **collimatore** e ripeti.
   Senza polvere visibile sulla fenditura, lo script non può verificare il collimatore.
4. Fuoco del **telescopio**: sposta il Sole lungo la fenditura finché un bordo è vicino al centro del fotogramma, poi
   - **a mano:** clicca su **Azzera storico**, ruota il fuoco e cerca il minimo della curva rossa; oppure
   - **con un motore:** usa l'autofocus (sotto).
5. La **modalità Ordine 0** (reticolo come specchio) misura lo spessore dell'immagine della fenditura.
6. Clicca su **■ Ferma** e chiudi la finestra prima di avviare uno script di scansione, come
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Autofocus del telescopio
Serve un focheggiatore motorizzato collegato a SharpCap, già vicino al fuoco.

<img src="window_autofocus.png" width="700" alt="Autofocus del telescopio">

1. Clicca su **■ Ferma** e controlla *Passo*, *Punti*, *Fotogrammi/punto* e *Gioco* (in passi del focheggiatore).
2. Clicca su **▶ Autofocus del telescopio**. Lo script mostra la corsa del motore e **chiede conferma**.
3. Misura il lembo in ogni punto, sempre nello stesso verso, e si ferma sul più nitido.

- **■ Ferma** lo interrompe. Il motore non esce mai dalla corsa confermata.
- Se il risultato non è migliore di quello iniziale, il focheggiatore torna alla posizione iniziale.
- *Passo*: se la curva è piatta, aumentalo; se il bordo si perde agli estremi, riducilo. Il *Gioco* deve superare il gioco
  reale del focheggiatore (grande nella messa a fuoco con lo specchio).
- Con cattivo seeing, usa più fotogrammi per punto.

> **Funzione nuova, per ora provata solo in simulazione.** La prima volta resta accanto al telescopio e inizia con una corsa
> piccola.

## Parametri predefiniti
Modificabili nella finestra e ricordati: pixel, binning, fenditura 7 µm, collimatore 80 mm, obiettivo camera 125 mm, focale del
telescopio 500 mm, seeing 3″ e i valori dell'autofocus. Fissi all'inizio dello script (`DEFAULTS`): reticolo 2400 linee/mm e
angolo di diffrazione 38° (Sol'Ex).

## Novità
**v1.8.0**
- **Autofocus del telescopio** con un focheggiatore motorizzato collegato a SharpCap.
- La finestra si apre da sola all'avvio dello script, e se ne può aprire una sola.
- *Ferma*: il formato di uscita originale di SharpCap viene controllato dopo il ripristino, con un avviso se non riesce.
- Nuovi campi per le focali del collimatore e dell'obiettivo della camera; i valori vengono ricordati.
- Indicazioni più chiare su altezza della ROI, posa e bordo del Sole.
- Il grafico del lembo ora si confronta con il lembo migliore visto.
- Corretto: la finestra diceva che tutto era vicino al fuoco migliore anche senza un bordo del Sole per verificare il telescopio.
- Grazie a **K. M. Harrison** per le prove della v1.7.1 e i suggerimenti.

## Autori
© 2026 **Prof. Dr. Luis Humberto C. Andrade** e **Sandro Marcio Lima** — Gruppo di spettroscopia ottica e fototermica
(GEOF), Università Statale del Mato Grosso do Sul (UEMS), Dourados-MS, Brasile.

Sviluppato con l'aiuto dell'intelligenza artificiale **Claude (Anthropic)**. Licenza MIT (vedi `LICENSE`).
Storia delle versioni e citazione: vedi il [README in inglese](README.md).
