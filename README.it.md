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
| Larghezza delle righe spettrali (asse spettrale) | fuoco dell'obiettivo della camera (125 mm) |
| Larghezza delle tracce di polvere sulla fenditura (asse della fenditura) | fuoco del collimatore (80 mm) e astigmatismo |
| Larghezza del lembo solare (lembo al centro della fenditura) | fuoco del telescopio |
| Spessore dell'immagine della fenditura all'ordine 0 | fuoco della camera senza la dispersione del reticolo |

I risultati sono mostrati in grafici e **curve a V** (larghezza × tempo): il minimo di ogni curva è il fuoco migliore.
Una diagnosi in testo indica che cosa regolare.

## Requisiti
- SharpCap 4.x **Pro** (script)
- Camera monocromatica compatibile con SharpCap (provato con una QHY183M)

## Installazione
1. Scarica `pySolex_Foccus.py` (clicca sul file, poi su *Download raw file*). L'icona è incorporata.
2. In SharpCap: **Scripting → Run Script…** e scegli il file.
3. Clicca sul pulsante **pySolex-Foccus** nella barra di SharpCap.
   Per caricarlo ogni volta: **File → SharpCap Settings → Startup Scripts**.

## Uso rapido
> Non guardare mai il Sole nel telescopio o in un cercatore/telescopio guida senza filtro.

1. Sole fermo sulla fenditura, riga Hα al centro della ROI, senza saturazione. Clicca su **▶ Avvia**.
2. Clicca su **Azzera storico** e ruota lentamente il **fuoco della camera**, passando per il punto migliore: il minimo
   della curva blu è il fuoco.
3. Se i minimi delle righe (blu) e della polvere (arancione) non coincidono, regola il **collimatore** e ripeti.
4. Porta il lembo al centro della fenditura, clicca su **Azzera storico** e ruota il **fuoco del telescopio**: il minimo
   della curva rossa è il fuoco.
5. Il **modo ordine 0** (reticolo come specchio) misura lo spessore dell'immagine della fenditura.
6. Clicca su **■ Ferma** e chiudi la finestra prima di avviare uno script di scansione, come
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Parametri predefiniti
Modificabili nella finestra: pixel 2,4 µm, binning 2, fenditura 7 µm, focale del telescopio 500 mm, seeing 3″.
Fissati all'inizio dello script (`DEFAULTS`): collimatore 80 mm, obiettivo della camera 125 mm, reticolo 2400 linee/mm.

## Autori
© 2026 **Prof. Dr. Luis Humberto C. Andrade** e **Sandro Marcio Lima** — Gruppo di spettroscopia ottica e fototermica
(GEOF), Università Statale del Mato Grosso do Sul (UEMS), Dourados-MS, Brasile.

Sviluppato con l'aiuto dell'intelligenza artificiale **Claude (Anthropic)**. Licenza MIT (vedi `LICENSE`).
Storia delle versioni e citazione: vedi il [README in inglese](README.md).
