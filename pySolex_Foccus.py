# -*- coding: utf-8 -*-
"""
pySolex-Foccus - focus and alignment assistant for the Sol'Ex spectroheliograph (SharpCap, IronPython)

Copyright (c) 2026 Prof. Dr. Luis Humberto C. Andrade and Sandro Marcio Lima
Optical and Photothermal Spectroscopy Group (GEOF), State University of Mato Grosso do Sul (UEMS), Brazil
MIT License (see LICENSE).
Developed by L. H. C. Andrade and S. M. Lima, with the assistance of the artificial intelligence Claude (Anthropic).

Installation: SharpCap > Scripting > Run Script... > select this file. The window opens by itself, and the
"pySolex-Foccus" button in the SharpCap toolbar opens it again.
(Every time: SharpCap > File > SharpCap Settings > Startup Scripts.)

The script captures frames from the live view (temporary FITS) and measures the sharpness of
  * fine spectral lines   -> camera lens focus, spectral axis
  * dust lines on the slit -> slit axis (camera lens / collimator)
  * solar limb            -> telescope focus
and tells what to adjust. The telescope can also be focused automatically with a motor focuser connected to
SharpCap (the motor sweeps a small range, confirmed by the user, and stops at the sharpest limb). Do not run it together with the scanning script.
Frame: rows = wavelength, columns = position along the slit.
Window in English, Portuguese, French and Italian.
"""
VERSION = "1.8.0"
AUTHOR = "L. H. C. Andrade & S. M. Lima"
DEFAULTS = dict(pixel_um=2.4, binning=2, slit_um=7.0, f_col=80.0, f_cam=125.0, grooves=2400.0,
                beta_deg=38.0, f_tel=500.0, seeing_arcsec=3.0, avg_frames=1, interval_s=1.0,
                af_step=50, af_points=11, af_frames=5, af_backlash=200, autoopen=1)
INT_KEYS = ("binning", "avg_frames", "af_step", "af_points", "af_frames", "af_backlash", "autoopen")

# ============================================================================
#  NÚCLEO DE ANÁLISE (Python puro, compatível com IronPython 3.4 do SharpCap)
# ============================================================================
import math
import struct

NAN = float("nan")

# ============================================================================
#  LANGUAGES. Key = Portuguese text; values = (English, French, Italian)
# ============================================================================
LANGS = [("en", "English"), ("pt", "Português"), ("fr", "Français"), ("it", "Italiano")]
_LANG = ["en"]
TR = {
    "▶ Autofoco do telescópio":
        ("▶ Telescope autofocus",
         "▶ Autofocus du télescope",
         "▶ Autofocus del telescopio"),
    "Colimador mm":
        ("Collimator mm",
         "Collimateur mm",
         "Collimatore mm"),
    "Lente da câmera mm":
        ("Camera lens mm",
         "Objectif caméra mm",
         "Obiettivo camera mm"),
    "Passo":
        ("Step",
         "Pas",
         "Passo"),
    "Pontos":
        ("Points",
         "Points",
         "Punti"),
    "Quadros/ponto":
        ("Frames/point",
         "Images/point",
         "Fotogrammi/punto"),
    "Folga":
        ("Backlash",
         "Jeu",
         "Gioco"),
    "Abrir esta janela ao rodar o script":
        ("Open this window when the script runs",
         "Ouvrir cette fenêtre au lancement du script",
         "Apri questa finestra all'avvio dello script"),
    "Para focar o telescópio, traga a borda do Sol para perto do meio do quadro: agora não há borda para medir.":
        ("To focus the telescope, bring the edge of the Sun near the middle of the frame: there is no edge to measure now.",
         "Pour la mise au point du télescope, amenez le bord du Soleil près du milieu de l'image : il n'y a pas de bord à mesurer actuellement.",
         "Per mettere a fuoco il telescopio, porta il bordo del Sole vicino al centro del fotogramma: ora non c'è un bordo da misurare."),
    "Linhas do espectro nítidas, mas o foco do TELESCÓPIO ainda não foi verificado.":
        ("Spectral lines sharp, but the TELESCOPE focus has not been checked yet.",
         "Raies spectrales nettes, mais la mise au point du TÉLESCOPE n'a pas encore été vérifiée.",
         "Righe spettrali nitide, ma il fuoco del TELESCOPIO non è ancora stato verificato."),
    "Poucas linhas finas no quadro: use uma ROI mais alta (cerca de 240 linhas em bin 1).":
        ("Few fine lines in the frame: use a taller ROI (about 240 rows at bin 1).",
         "Peu de raies fines dans l'image : utilisez une ROI plus haute (environ 240 lignes en bin 1).",
         "Poche righe sottili nel fotogramma: usa una ROI più alta (circa 240 righe in bin 1)."),
    "ATENÇÃO: o formato de saída do SharpCap ficou em FITS. Escolha de novo %s no SharpCap.":
        ("WARNING: the SharpCap output format is still FITS. Select %s again in SharpCap.",
         "ATTENTION : le format de sortie de SharpCap est resté en FITS. Choisissez de nouveau %s dans SharpCap.",
         "ATTENZIONE: il formato di uscita di SharpCap è rimasto FITS. Seleziona di nuovo %s in SharpCap."),
    "Nenhum focalizador motorizado conectado no SharpCap.":
        ("No motor focuser is connected in SharpCap.",
         "Aucun focuser motorisé n'est connecté dans SharpCap.",
         "Nessun focheggiatore motorizzato collegato in SharpCap."),
    "A varredura iria de %d a %d, fora do curso do focalizador (0 a %s). O motor não foi movido. Diminua o passo, os pontos ou a folga.":
        ("The sweep would go from %d to %d, outside the focuser range (0 to %s). The motor was not moved. Reduce the step, the points or the backlash.",
         "Le balayage irait de %d à %d, hors de la course du focuser (0 à %s). Le moteur n'a pas bougé. Réduisez le pas, les points ou le jeu.",
         "La scansione andrebbe da %d a %d, fuori dalla corsa del focheggiatore (0 a %s). Il motore non è stato mosso. Riduci il passo, i punti o il gioco."),
    "O motor vai se mover entre %d e %d (agora está em %d), em %d pontos.\n\nO Sol deve estar parado na fenda, com uma borda perto do meio do quadro e sem saturar. Confirme que esse curso está livre.\n\nComeçar?":
        ("The motor will move between %d and %d (it is now at %d), in %d points.\n\nThe Sun must be stationary on the slit, with one edge near the middle of the frame and not saturated. Make sure this range is free.\n\nStart?",
         "Le moteur va se déplacer entre %d et %d (il est maintenant à %d), en %d points.\n\nLe Soleil doit être immobile sur la fente, avec un bord près du milieu de l'image et sans saturation. Vérifiez que cette course est libre.\n\nCommencer ?",
         "Il motore si muoverà tra %d e %d (ora è a %d), in %d punti.\n\nIl Sole deve essere fermo sulla fenditura, con un bordo vicino al centro del fotogramma e senza saturazione. Verifica che questa corsa sia libera.\n\nIniziare?"),
    "Autofoco: medindo antes de mover o motor…":
        ("Autofocus: measuring before moving the motor…",
         "Autofocus : mesure avant de déplacer le moteur…",
         "Autofocus: misura prima di muovere il motore…"),
    "Autofoco: ponto %d de %d…":
        ("Autofocus: point %d of %d…",
         "Autofocus : point %d sur %d…",
         "Autofocus: punto %d di %d…"),
    "O focalizador não terminou o movimento.":
        ("The focuser did not finish the movement.",
         "Le focuser n'a pas terminé le mouvement.",
         "Il focheggiatore non ha terminato il movimento."),
    "Imagem saturada: reduza a exposição ou o ganho. O motor não foi movido.":
        ("Saturated image: reduce exposure or gain. The motor was not moved.",
         "Image saturée : réduisez l'exposition ou le gain. Le moteur n'a pas bougé.",
         "Immagine satura: riduci l'esposizione o il guadagno. Il motore non è stato mosso."),
    "Não há borda do Sol perto do meio do quadro. O motor não foi movido.":
        ("There is no solar edge near the middle of the frame. The motor was not moved.",
         "Il n'y a pas de bord du Soleil près du milieu de l'image. Le moteur n'a pas bougé.",
         "Non c'è un bordo del Sole vicino al centro del fotogramma. Il motore non è stato mosso."),
    "O melhor ponto está no fim da varredura (posição %d). O focalizador ficou lá: clique de novo no autofoco para continuar.":
        ("The best point is at the end of the sweep (position %d). The focuser stayed there: click autofocus again to continue.",
         "Le meilleur point est au bout du balayage (position %d). Le focuser y est resté : cliquez de nouveau sur l'autofocus pour continuer.",
         "Il punto migliore è alla fine della scansione (posizione %d). Il focheggiatore è rimasto lì: clicca di nuovo sull'autofocus per continuare."),
    "Telescópio focado na posição %d: limbo de %.1f px (%.1f″). Antes: %.1f px na posição %d.":
        ("Telescope focused at position %d: limb %.1f px (%.1f″). Before: %.1f px at position %d.",
         "Télescope au point à la position %d : limbe de %.1f px (%.1f″). Avant : %.1f px à la position %d.",
         "Telescopio a fuoco alla posizione %d: lembo %.1f px (%.1f″). Prima: %.1f px alla posizione %d."),
    "O resultado não ficou melhor que o inicial (turbulência?). O focalizador voltou à posição %d. Tente com mais quadros por ponto.":
        ("The result was not better than at the start (seeing?). The focuser went back to position %d. Try more frames per point.",
         "Le résultat n'est pas meilleur qu'au départ (turbulence ?). Le focuser est revenu à la position %d. Essayez avec plus d'images par point.",
         "Il risultato non è migliore di quello iniziale (seeing?). Il focheggiatore è tornato alla posizione %d. Prova con più fotogrammi per punto."),
    "A largura do limbo quase não mudou: aumente o passo. O focalizador voltou à posição %d.":
        ("The limb width hardly changed: increase the step. The focuser went back to position %d.",
         "La largeur du limbe n'a presque pas changé : augmentez le pas. Le focuser est revenu à la position %d.",
         "La larghezza del lembo è cambiata pochissimo: aumenta il passo. Il focheggiatore è tornato alla posizione %d."),
    "A borda do Sol sumiu em muitos pontos: diminua o passo ou recentre o Sol. O focalizador voltou à posição %d.":
        ("The solar edge was lost at many points: reduce the step or re-center the Sun. The focuser went back to position %d.",
         "Le bord du Soleil a été perdu sur de nombreux points : réduisez le pas ou recentrez le Soleil. Le focuser est revenu à la position %d.",
         "Il bordo del Sole è stato perso in molti punti: riduci il passo o ricentra il Sole. Il focheggiatore è tornato alla posizione %d."),
    "Autofoco interrompido na posição %d. A posição inicial era %d.":
        ("Autofocus stopped at position %d. The initial position was %d.",
         "Autofocus interrompu à la position %d. La position initiale était %d.",
         "Autofocus interrotto alla posizione %d. La posizione iniziale era %d."),
    "A posição inicial era %d.":
        ("The initial position was %d.",
         "La position initiale était %d.",
         "La posizione iniziale era %d."),
    "Autofoco do telescópio – largura do limbo (px)":
        ("Telescope autofocus – limb width (px)",
         "Autofocus du télescope – largeur du limbe (px)",
         "Autofocus del telescopio – larghezza del lembo (px)"),
    "posição do focalizador (passos)":
        ("focuser position (steps)",
         "position du focuser (pas)",
         "posizione del focheggiatore (passi)"),
    "pixels a partir da borda":
        ("pixels from the edge",
         "pixels à partir du bord",
         "pixel dal bordo"),
    "FITS truncado":
        ("Truncated FITS file",
         "Fichier FITS tronqué",
         "File FITS troncato"),
    "Sem espectro reconhecível: o Sol está na fenda? Verifique a exposição.":
        ("No recognizable spectrum: is the Sun on the slit? Check the exposure.",
         "Pas de spectre reconnaissable : le Soleil est-il sur la fente ? Vérifiez l'exposition.",
         "Nessuno spettro riconoscibile: il Sole è sulla fenditura? Controlla l'esposizione."),
    "Linha da fenda não encontrada: gire a rede até a ordem 0 (linha clara contínua) e confira a exposição.":
        ("Slit line not found: rotate the grating to order 0 (continuous bright line) and check the exposure.",
         "Image de la fente introuvable : tournez le réseau jusqu'à l'ordre 0 (ligne claire continue) et vérifiez l'exposition.",
         "Immagine della fenditura non trovata: ruota il reticolo fino all'ordine 0 (linea chiara continua) e controlla l'esposizione."),
    "Linha da fenda muito curta ou fraca.":
        ("Slit line too short or too faint.",
         "Image de la fente trop courte ou trop faible.",
         "Immagine della fenditura troppo corta o troppo debole."),
    "Saturado (%.1f%% dos pixels): reduza exposição ou ganho.":
        ("Saturated (%.1f%% of the pixels): reduce exposure or gain.",
         "Saturé (%.1f%% des pixels) : réduisez l'exposition ou le gain.",
         "Saturo (%.1f%% dei pixel): riduci l'esposizione o il guadagno."),
    "Sinal fraco (pico %.0f%% da escala): aumente exposição ou ganho.":
        ("Weak signal (peak %.0f%% of full scale): increase exposure or gain.",
         "Signal faible (maximum à %.0f%% de l'échelle) : augmentez l'exposition ou le gain.",
         "Segnale debole (picco al %.0f%% della scala): aumenta l'esposizione o il guadagno."),
    "Sinal insuficiente para diagnosticar o foco: só a largura das linhas é mostrada. Ajuste exposição/ganho até o contínuo ficar em 60–70% do histograma.":
        ("Not enough signal to diagnose the focus: only the line width is shown. Adjust exposure/gain until the continuum is at 60–70% of the histogram.",
         "Signal insuffisant pour diagnostiquer la mise au point : seule la largeur des raies est affichée. Réglez l'exposition/le gain pour que le continu soit à 60–70% de l'histogramme.",
         "Segnale insufficiente per diagnosticare la messa a fuoco: viene mostrata solo la larghezza delle righe. Regola esposizione/guadagno finché il continuo è al 60–70% dell'istogramma."),
    "Linhas finas: %.2f px (limite teórico %.2f px).":
        ("Fine lines: %.2f px (theoretical limit %.2f px).",
         "Raies fines : %.2f px (limite théorique %.2f px).",
         "Righe sottili: %.2f px (limite teorico %.2f px)."),
    "Linhas finas não encontradas: o foco da câmera está muito longe. Gire o foco da câmera até aparecerem linhas escuras finas.":
        ("Fine lines not found: the camera focus is far off. Turn the camera lens focus until thin dark lines appear.",
         "Raies fines introuvables : la mise au point de la caméra est très loin. Tournez la mise au point de l'objectif caméra jusqu'à voir des raies sombres et fines.",
         "Righe sottili non trovate: il fuoco della camera è molto lontano. Ruota il fuoco dell'obiettivo della camera finché compaiono righe scure sottili."),
    "direita":
        ("right",
         "droite",
         "destra"),
    "esquerda":
        ("left",
         "gauche",
         "sinistra"),
    "Linhas finas num extremo da fenda e largas à %s → câmera/objetiva INCLINADA em relação ao espectro.":
        ("Lines thin at one end of the slit and wide on the %s → camera/lens TILTED relative to the spectrum.",
         "Raies fines à une extrémité de la fente et larges à %s → caméra/objectif INCLINÉ par rapport au spectre.",
         "Righe sottili a un'estremità della fenditura e larghe a %s → camera/obiettivo INCLINATO rispetto allo spettro."),
    "Linhas E poeira borradas → ajuste o FOCO DA CÂMERA.":
        ("Lines AND dust blurred → adjust the CAMERA LENS FOCUS.",
         "Raies ET poussières floues → réglez la MISE AU POINT DE LA CAMÉRA.",
         "Righe E polvere sfocate → regola il FUOCO DELLA CAMERA."),
    "Linhas borradas, poeira nítida → foco da câmera no foco 'sagital'. Faça a varredura do foco da câmera: se os mínimos não coincidirem, é o COLIMADOR.":
        ("Lines blurred, dust sharp → camera at the 'sagittal' focus. Sweep the camera lens focus: if the minima do not coincide, it is the COLLIMATOR.",
         "Raies floues, poussières nettes → caméra au foyer « sagittal ». Balayez la mise au point de la caméra : si les minimums ne coïncident pas, c'est le COLLIMATEUR.",
         "Righe sfocate, polvere nitida → camera sul fuoco 'sagittale'. Fai scorrere il fuoco della camera: se i minimi non coincidono, è il COLLIMATORE."),
    "Linhas nítidas, poeira borrada → ASTIGMATISMO: a fenda não está no foco da lente colimadora. Ajuste o COLIMADOR.":
        ("Lines sharp, dust blurred → ASTIGMATISM: the slit is not at the focus of the collimator lens. Adjust the COLLIMATOR.",
         "Raies nettes, poussières floues → ASTIGMATISME : la fente n'est pas au foyer du collimateur. Réglez le COLLIMATEUR.",
         "Righe nitide, polvere sfocata → ASTIGMATISMO: la fenditura non è nel fuoco del collimatore. Regola il COLLIMATORE."),
    "Linhas espectrais borradas → ajuste o FOCO DA CÂMERA.":
        ("Spectral lines blurred → adjust the CAMERA LENS FOCUS.",
         "Raies spectrales floues → réglez la MISE AU POINT DE LA CAMÉRA.",
         "Righe spettrali sfocate → regola il FUOCO DELLA CAMERA."),
    "Espectrógrafo nítido, limbo borrado → ajuste o FOCO DO TELESCÓPIO (a turbulência também alarga o limbo).":
        ("Spectrograph sharp, limb blurred → adjust the TELESCOPE FOCUS (seeing also widens the limb).",
         "Spectrographe net, limbe flou → réglez la MISE AU POINT DU TÉLESCOPE (la turbulence élargit aussi le limbe).",
         "Spettrografo nitido, lembo sfocato → regola il FUOCO DEL TELESCOPIO (anche il seeing allarga il lembo)."),
    "Varredura: mínimos das linhas e da poeira em pontos diferentes (separação = %.1f× a profundidade de foco) → ajuste o COLIMADOR.":
        ("Sweep: minima of the lines and of the dust at different points (separation = %.1f× the depth of focus) → adjust the COLLIMATOR.",
         "Balayage : minimums des raies et des poussières à des points différents (écart = %.1f× la profondeur de foyer) → réglez le COLLIMATEUR.",
         "Scorrimento: minimi delle righe e della polvere in punti diversi (separazione = %.1f× la profondità di fuoco) → regola il COLLIMATORE."),
    "Varredura: mínimos das linhas e da poeira coincidem → colimador OK.":
        ("Sweep: minima of the lines and of the dust coincide → collimator OK.",
         "Balayage : les minimums des raies et des poussières coïncident → collimateur OK.",
         "Scorrimento: i minimi delle righe e della polvere coincidono → collimatore OK."),
    "Sem riscos de poeira na fenda: não é possível avaliar o colimador. Se ele já estava ajustado, não mexa nele.":
        ("No dust lines on the slit: the collimator cannot be checked. If it was already adjusted, leave it as it is.",
         "Pas de traces de poussière sur la fente : le collimateur ne peut pas être vérifié. S'il était déjà réglé, n'y touchez pas.",
         "Nessuna traccia di polvere sulla fenditura: il collimatore non può essere verificato. Se era già regolato, non toccarlo."),
    "Tudo próximo do melhor foco ✓":
        ("Everything close to the best focus ✓",
         "Tout est proche de la meilleure mise au point ✓",
         "Tutto vicino al fuoco migliore ✓"),
    "Linha da fenda saturada (%.1f%% dos pixels): reduza exposição/ganho ou use o filtro Hα / ND.":
        ("Slit line saturated (%.1f%% of the pixels): reduce exposure/gain or use the Hα / ND filter.",
         "Image de la fente saturée (%.1f%% des pixels) : réduisez l'exposition/le gain ou utilisez le filtre Hα / ND.",
         "Immagine della fenditura satura (%.1f%% dei pixel): riduci esposizione/guadagno o usa il filtro Hα / ND."),
    "Linha da fenda fraca (pico %.0f%% da escala): aumente exposição ou ganho.":
        ("Slit line faint (peak %.0f%% of full scale): increase exposure or gain.",
         "Image de la fente faible (maximum à %.0f%% de l'échelle) : augmentez l'exposition ou le gain.",
         "Immagine della fenditura debole (picco al %.0f%% della scala): aumenta l'esposizione o il guadagno."),
    "Linha da fenda grossa (%.1f px; esperado ≈ %.1f px): gire o foco da câmera.":
        ("Slit line thick (%.1f px; expected ≈ %.1f px): turn the camera lens focus.",
         "Image de la fente épaisse (%.1f px ; attendu ≈ %.1f px) : tournez la mise au point de la caméra.",
         "Immagine della fenditura spessa (%.1f px; atteso ≈ %.1f px): ruota il fuoco della camera."),
    "Linha da fenda fina, mas entalhes borrados → ASTIGMATISMO: ajuste o COLIMADOR.":
        ("Slit line thin, but dust notches blurred → ASTIGMATISM: adjust the COLLIMATOR.",
         "Image de la fente fine, mais encoches floues → ASTIGMATISME : réglez le COLLIMATEUR.",
         "Immagine della fenditura sottile, ma tacche sfocate → ASTIGMATISMO: regola il COLLIMATORE."),
    "Espessura da linha cresce de um extremo ao outro → câmera INCLINADA.":
        ("Line thickness grows from one end to the other → camera TILTED.",
         "L'épaisseur de la ligne augmente d'une extrémité à l'autre → caméra INCLINÉE.",
         "Lo spessore della linea cresce da un'estremità all'altra → camera INCLINATA."),
    "no centro":
        ("at the center",
         "au centre",
         "al centro"),
    "nas pontas":
        ("at the ends",
         "aux extrémités",
         "alle estremità"),
    "Linha mais grossa %s → curvatura de campo da objetiva: escolha um foco de compromisso (priorize o centro).":
        ("Line thicker %s → field curvature of the lens: choose a compromise focus (give priority to the center).",
         "Ligne plus épaisse %s → courbure de champ de l'objectif : choisissez un compromis (priorité au centre).",
         "Linea più spessa %s → curvatura di campo dell'obiettivo: scegli un fuoco di compromesso (dai priorità al centro)."),
    "Mínimos da espessura e dos entalhes em pontos diferentes (separação = %.1f× a profundidade de foco) → ajuste o COLIMADOR.":
        ("Minima of the thickness and of the notches at different points (separation = %.1f× the depth of focus) → adjust the COLLIMATOR.",
         "Minimums de l'épaisseur et des encoches à des points différents (écart = %.1f× la profondeur de foyer) → réglez le COLLIMATEUR.",
         "Minimi dello spessore e delle tacche in punti diversi (separazione = %.1f× la profondità di fuoco) → regola il COLLIMATORE."),
    "Mínimos da espessura e dos entalhes coincidem → colimador OK.":
        ("Minima of the thickness and of the notches coincide → collimator OK.",
         "Les minimums de l'épaisseur et des encoches coïncident → collimateur OK.",
         "I minimi dello spessore e delle tacche coincidono → collimatore OK."),
    "Melhor foco da espessura no instante %.0f s do histórico.":
        ("Best thickness focus at %.0f s in the history.",
         "Meilleure mise au point (épaisseur) à %.0f s dans l'historique.",
         "Fuoco migliore dello spessore a %.0f s nello storico."),
    "Nenhum entalhe de poeira detectado na linha da fenda (fenda limpa ou sinal fraco).":
        ("No dust notches detected on the slit line (clean slit or weak signal).",
         "Aucune encoche de poussière détectée sur l'image de la fente (fente propre ou signal faible).",
         "Nessuna tacca di polvere rilevata sull'immagine della fenditura (fenditura pulita o segnale debole)."),
    "Ordem 0 é luz branca: faça o ajuste final na Hα (o foco muda um pouco com a cor).":
        ("Order 0 is white light: make the final adjustment in Hα (the focus changes slightly with color).",
         "L'ordre 0 est en lumière blanche : faites le réglage final en Hα (la mise au point varie un peu avec la couleur).",
         "L'ordine 0 è luce bianca: fai la regolazione finale in Hα (il fuoco cambia un po' con il colore)."),
    "  (desenvolvido com auxílio de Claude, Anthropic)":
        ("  (developed with the assistance of Claude, Anthropic)",
         "  (développé avec l'aide de Claude, Anthropic)",
         "  (sviluppato con l'aiuto di Claude, Anthropic)"),
    "▶ Iniciar":
        ("▶ Start",
         "▶ Démarrer",
         "▶ Avvia"),
    "■ Parar":
        ("■ Stop",
         "■ Arrêter",
         "■ Ferma"),
    "Zerar histórico":
        ("Reset history",
         "Remettre à zéro",
         "Azzera storico"),
    "Re-escolher linhas":
        ("Re-pick lines",
         "Rechoisir les raies",
         "Riscegli le righe"),
    "Salvar PNG":
        ("Save PNG",
         "Enreg. PNG",
         "Salva PNG"),
    "Modo: Hα":
        ("Mode: Hα",
         "Mode : Hα",
         "Modo: Hα"),
    "Modo: Ordem 0":
        ("Mode: Order 0",
         "Mode : ordre 0",
         "Modo: ordine 0"),
    "Pixel µm":
        ("Pixel µm",
         "Pixel µm",
         "Pixel µm"),
    "Bin":
        ("Bin",
         "Bin",
         "Bin"),
    "Fenda µm":
        ("Slit µm",
         "Fente µm",
         "Fend. µm"),
    "Focal mm":
        ("Focal mm",
         "Focale mm",
         "Focale mm"),
    "Seeing ″":
        ("Seeing ″",
         "Seeing ″",
         "Seeing ″"),
    "Média":
        ("Avg",
         "Moy.",
         "Media"),
    "Interv. s":
        ("Interv. s",
         "Interv. s",
         "Interv. s"),
    "Parado. Deixe o SharpCap em visualização ao vivo com o Sol parado na fenda.":
        ("Stopped. Keep SharpCap in live view with the Sun stationary on the slit.",
         "Arrêté. Laissez SharpCap en vue directe, avec le Soleil immobile sur la fente.",
         "Fermo. Lascia SharpCap in visione dal vivo con il Sole fermo sulla fenditura."),
    "COMO USAR\n1. Sol parado na fenda (acompanhamento ligado), Hα no centro da ROI. Use uma ROI mais alta que a da captura (cerca de 240 linhas em bin 1), para incluir linhas finas, e exposição menor, para não saturar.\n2. Confira as distâncias focais do colimador, da lente da câmera e do telescópio.\n3. ▶ Iniciar. O formato de saída original do SharpCap é restaurado ao parar.\n4. Zerar → gire DEVAGAR o foco da câmera, passando pelo melhor ponto: o mínimo da curva azul é o foco.\n5. Se os mínimos das linhas (azul) e da poeira (laranja) não coincidirem, ajuste o colimador e repita. Sem poeira visível na fenda, o colimador não pode ser avaliado.\n6. Telescópio: mova o Sol ao longo da fenda até uma borda ficar perto do meio do quadro. À mão: Zerar → gire o foco e procure o mínimo do limbo (vermelho).\n   Com motor: ■ Parar → ▶ Autofoco do telescópio. Ele pede confirmação, varre Pontos × Passo em torno da posição atual e para no limbo mais nítido. ■ Parar interrompe.\n7. ■ Parar, feche esta janela e rode o script de varredura.\nORDEM 0: botão Modo → rede como espelho; mede a espessura da fenda (câmera) e os entalhes de poeira (colimador). Ajuste final sempre na Hα.":
        ("HOW TO USE\n1. Sun stationary on the slit (tracking on), Hα in the center of the ROI. Use a taller ROI than for imaging (about 240 rows at bin 1), to include fine lines, and a shorter exposure, to avoid saturation.\n2. Check the focal lengths of the collimator, camera lens and telescope.\n3. ▶ Start. The original SharpCap output format is restored when you stop.\n4. Reset history → SLOWLY turn the camera lens focus, passing through the best point: the minimum of the blue curve is the focus.\n5. If the minima of the lines (blue) and of the dust (orange) do not coincide, adjust the collimator and repeat. With no visible dust on the slit, the collimator cannot be checked.\n6. Telescope: move the Sun along the slit until one edge is near the middle of the frame. By hand: Reset history → turn the focus and look for the minimum of the limb (red).\n   With a motor: ■ Stop → ▶ Telescope autofocus. It asks for confirmation, sweeps Points × Step around the current position and stops at the sharpest limb. ■ Stop interrupts it.\n7. ■ Stop, close this window and run the scanning script.\nORDER 0: Mode button → grating as a mirror; it measures the slit thickness (camera) and the dust notches (collimator). Always make the final adjustment in Hα.",
         "MODE D'EMPLOI\n1. Soleil immobile sur la fente (suivi activé), Hα au centre de la ROI. Utilisez une ROI plus haute que pour l'imagerie (environ 240 lignes en bin 1), pour inclure des raies fines, et une pose plus courte, pour ne pas saturer.\n2. Vérifiez les focales du collimateur, de l'objectif caméra et du télescope.\n3. ▶ Démarrer. Le format de sortie d'origine de SharpCap est rétabli à l'arrêt.\n4. Remettre à zéro → tournez LENTEMENT la mise au point de la caméra en passant par le meilleur point : le minimum de la courbe bleue est le foyer.\n5. Si les minimums des raies (bleu) et des poussières (orange) ne coïncident pas, réglez le collimateur et recommencez. Sans poussière visible sur la fente, le collimateur ne peut pas être vérifié.\n6. Télescope : déplacez le Soleil le long de la fente jusqu'à ce qu'un bord soit près du milieu de l'image. À la main : Remettre à zéro → tournez la mise au point et cherchez le minimum du limbe (rouge).\n   Avec un moteur : ■ Arrêter → ▶ Autofocus du télescope. Il demande confirmation, balaie Points × Pas autour de la position actuelle et s'arrête au limbe le plus net. ■ Arrêter l'interrompt.\n7. ■ Arrêter, fermez cette fenêtre et lancez le script de balayage.\nORDRE 0 : bouton Mode → réseau en miroir ; mesure l'épaisseur de la fente (caméra) et les encoches de poussière (collimateur). Réglage final toujours en Hα.",
         "COME SI USA\n1. Sole fermo sulla fenditura (inseguimento attivo), Hα al centro della ROI. Usa una ROI più alta di quella per le riprese (circa 240 righe in bin 1), per includere righe sottili, e una posa più breve, per non saturare.\n2. Controlla le focali del collimatore, dell'obiettivo della camera e del telescopio.\n3. ▶ Avvia. Il formato di uscita originale di SharpCap viene ripristinato quando fermi.\n4. Azzera storico → ruota LENTAMENTE il fuoco della camera passando per il punto migliore: il minimo della curva blu è il fuoco.\n5. Se i minimi delle righe (blu) e della polvere (arancione) non coincidono, regola il collimatore e ripeti. Senza polvere visibile sulla fenditura, il collimatore non può essere verificato.\n6. Telescopio: sposta il Sole lungo la fenditura finché un bordo è vicino al centro del fotogramma. A mano: Azzera storico → ruota il fuoco e cerca il minimo del lembo (rosso).\n   Con un motore: ■ Ferma → ▶ Autofocus del telescopio. Chiede conferma, esplora Punti × Passo intorno alla posizione attuale e si ferma sul lembo più nitido. ■ Ferma lo interrompe.\n7. ■ Ferma, chiudi questa finestra e avvia lo script di scansione.\nORDINE 0: pulsante Modo → reticolo come specchio; misura lo spessore della fenditura (camera) e le tacche di polvere (collimatore). Regolazione finale sempre in Hα."),
    "Valor numérico inválido nos parâmetros.":
        ("Invalid number in the parameters.",
         "Valeur numérique invalide dans les paramètres.",
         "Valore numerico non valido nei parametri."),
    "Modo ordem 0: rede como espelho, a fenda aparece como linha clara (use bin 1×1).":
        ("Order 0 mode: grating as a mirror, the slit appears as a bright line (use bin 1×1).",
         "Mode ordre 0 : réseau en miroir, la fente apparaît comme une ligne claire (utilisez le bin 1×1).",
         "Modo ordine 0: reticolo come specchio, la fenditura appare come una linea chiara (usa bin 1×1)."),
    "Modo Hα: espectro com linhas escuras.":
        ("Hα mode: spectrum with dark lines.",
         "Mode Hα : spectre avec des raies sombres.",
         "Modo Hα: spettro con righe scure."),
    "Relatório salvo: ":
        ("Report saved: ",
         "Rapport enregistré : ",
         "Rapporto salvato: "),
    "Nenhuma câmera aberta no SharpCap.":
        ("No camera open in SharpCap.",
         "Aucune caméra ouverte dans SharpCap.",
         "Nessuna camera aperta in SharpCap."),
    "O SharpCap não oferece saída FITS para esta câmera.":
        ("SharpCap does not offer FITS output for this camera.",
         "SharpCap ne propose pas de sortie FITS pour cette caméra.",
         "SharpCap non offre l'uscita FITS per questa camera."),
    "O SharpCap não gravou o quadro (a visualização ao vivo está ativa?)":
        ("SharpCap did not save the frame (is the live view running?)",
         "SharpCap n'a pas enregistré l'image (la vue directe est-elle active ?)",
         "SharpCap non ha salvato il fotogramma (la visione dal vivo è attiva?)"),
    "Erro: ":
        ("Error: ",
         "Erreur : ",
         "Errore: "),
    "Parando…":
        ("Stopping…",
         "Arrêt en cours…",
         "Arresto in corso…"),
    "Capturando…":
        ("Capturing…",
         "Capture en cours…",
         "Cattura in corso…"),
    "Parado. Formato de saída do SharpCap restaurado.":
        ("Stopped. SharpCap output format restored.",
         "Arrêté. Format de sortie de SharpCap rétabli.",
         "Fermo. Formato di uscita di SharpCap ripristinato."),
    "MODO ORDEM 0 (imagem da fenda)":
        ("ORDER 0 MODE (slit image)",
         "MODE ORDRE 0 (image de la fente)",
         "MODO ORDINE 0 (immagine della fenditura)"),
    "Pico: %.0f / %.0f (%.0f%%)  sat %.2f%%":
        ("Peak: %.0f / %.0f (%.0f%%)  sat %.2f%%",
         "Max : %.0f / %.0f (%.0f%%)  sat %.2f%%",
         "Picco: %.0f / %.0f (%.0f%%)  sat %.2f%%"),
    "Espessura da linha: %s px":
        ("Line thickness: %s px",
         "Épaisseur de la ligne : %s px",
         "Spessore della linea: %s px"),
    "  esperado (fenda %.0f µm): %.2f px":
        ("  expected (slit %.0f µm): %.2f px",
         "  attendu (fente %.0f µm) : %.2f px",
         "  atteso (fenditura %.0f µm): %.2f px"),
    "  melhor visto: %s px":
        ("  best seen: %s px",
         "  meilleur vu : %s px",
         "  migliore visto: %s px"),
    "Entalhes de poeira: %s px (%d)":
        ("Dust notches: %s px (%d)",
         "Encoches de poussière : %s px (%d)",
         "Tacche di polvere: %s px (%d)"),
    "Ao longo da fenda: ":
        ("Along the slit: ",
         "Le long de la fente : ",
         "Lungo la fenditura: "),
    "Separação dos mínimos: %.2f × prof. foco":
        ("Separation of minima: %.2f × depth of focus",
         "Écart des minimums : %.2f × prof. foyer",
         "Separazione dei minimi: %.2f × prof. fuoco"),
    "Ordem 0 – último quadro: %s   (%d × %d px)":
        ("Order 0 – last frame: %s   (%d × %d px)",
         "Ordre 0 – dernière image : %s   (%d × %d px)",
         "Ordine 0 – ultimo fotogramma: %s   (%d × %d px)"),
    "Linhas finas: %s px (%d)  = %s Å":
        ("Fine lines: %s px (%d)  = %s Å",
         "Raies fines : %s px (%d)  = %s Å",
         "Righe sottili: %s px (%d)  = %s Å"),
    "  limite teórico: %.2f px":
        ("  theoretical limit: %.2f px",
         "  limite théorique : %.2f px",
         "  limite teorico: %.2f px"),
    "  melhor visto:   %s px":
        ("  best seen:         %s px",
         "  meilleur vu :      %s px",
         "  migliore visto: %s px"),
    "Poeira: %s px (%d riscos)":
        ("Dust: %s px (%d lines)",
         "Poussières : %s px (%d traces)",
         "Polvere: %s px (%d tracce)"),
    "Limbo: %s px = %s″":
        ("Limb: %s px = %s″",
         "Limbe : %s px = %s″",
         "Lembo: %s px = %s″"),
    "Núcleo Hα: profundidade %.2f":
        ("Hα core: depth %.2f",
         "Cœur Hα : profondeur %.2f",
         "Nucleo Hα: profondità %.2f"),
    "Escala: %.3f Å/px · %.2f ″/px":
        ("Scale: %.3f Å/px · %.2f ″/px",
         "Échelle : %.3f Å/px · %.2f ″/px",
         "Scala: %.3f Å/px · %.2f ″/px"),
    "Último quadro: %s   (%d × %d px)":
        ("Last frame: %s   (%d × %d px)",
         "Dernière image : %s   (%d × %d px)",
         "Ultimo fotogramma: %s   (%d × %d px)"),
    "Aguardando quadros…  Clique em ▶ Iniciar.":
        ("Waiting for frames…  Click ▶ Start.",
         "En attente d'images…  Cliquez sur ▶ Démarrer.",
         "In attesa di fotogrammi…  Clicca su ▶ Avvia."),
    "melhor visto":
        ("best seen",
         "meilleur vu",
         "migliore visto"),
    "atual":
        ("current",
         "actuel",
         "attuale"),
    "Linha da fenda (ordem 0) – espessura %s px (esperado %.1f)":
        ("Slit line (order 0) – thickness %s px (expected %.1f)",
         "Image de la fente (ordre 0) – épaisseur %s px (attendu %.1f)",
         "Immagine della fenditura (ordine 0) – spessore %s px (atteso %.1f)"),
    "pixel através da linha da fenda":
        ("pixel across the slit line",
         "pixel en travers de l'image de la fente",
         "pixel attraverso l'immagine della fenditura"),
    "Perfil espectral – linhas finas %s px (limite %.1f)":
        ("Spectral profile – fine lines %s px (limit %.1f)",
         "Profil spectral – raies fines %s px (limite %.1f)",
         "Profilo spettrale – righe sottili %s px (limite %.1f)"),
    "Δλ em relação ao núcleo (Å)":
        ("Δλ from the line core (Å)",
         "Δλ par rapport au cœur (Å)",
         "Δλ rispetto al nucleo (Å)"),
    "Risco de poeira na fenda – FWHM %.2f px (%d riscos)":
        ("Dust line on the slit – FWHM %.2f px (%d lines)",
         "Trace de poussière – FWHM %.2f px (%d traces)",
         "Traccia di polvere – FWHM %.2f px (%d tracce)"),
    "pixel ao longo da fenda":
        ("pixel along the slit",
         "pixel le long de la fente",
         "pixel lungo la fenditura"),
    "Perfil ao longo da fenda – nenhum risco de poeira":
        ("Profile along the slit – no dust lines",
         "Profil le long de la fente – aucune trace de poussière",
         "Profilo lungo la fenditura – nessuna traccia di polvere"),
    "Borda do limbo – %.2f px (turbulência ≈ %.1f px)":
        ("Limb edge – %.2f px (seeing ≈ %.1f px)",
         "Bord du limbe – %.2f px (turbulence ≈ %.1f px)",
         "Bordo del lembo – %.2f px (seeing ≈ %.1f px)"),
    "Borda do limbo":
        ("Limb edge",
         "Bord du limbe",
         "Bordo del lembo"),
    "Ordem 0: o limbo não se aplica":
        ("Order 0: the limb does not apply",
         "Ordre 0 : le limbe ne s'applique pas",
         "Ordine 0: il lembo non si applica"),
    "Limbo não está no meio da fenda (mova o Sol em DEC até a borda cruzar o centro)":
        ("Limb not in the middle of the slit (move the Sun in DEC until it is)",
         "Limbe absent du milieu de la fente (déplacez le Soleil en DEC)",
         "Lembo non al centro della fenditura (sposta il Sole in DEC)"),
    "Sinal ao longo da fenda (%d px)":
        ("Signal along the slit (%d px)",
         "Signal le long de la fente (%d px)",
         "Segnale lungo la fenditura (%d px)"),
    "espessura da linha (espectral)":
        ("thickness (spectral)",
         "épaisseur (spectral)",
         "spessore (spettrale)"),
    "linhas finas (espectral)":
        ("fine lines (spectral)",
         "raies fines (spectral)",
         "righe sottili (spettrale)"),
    "entalhes (fenda)":
        ("notches (slit)",
         "encoches (fente)",
         "tacche (fenditura)"),
    "poeira (fenda)":
        ("dust (slit)",
         "poussières (fente)",
         "polvere (fenditura)"),
    "limbo (telescópio)":
        ("limb (telescope)",
         "limbe (télescope)",
         "lembo (telescopio)"),
    "Histórico / curvas em V – gire UM ajuste devagar, passando pelo ponto de foco":
        ("History / V-curves – turn ONE adjustment slowly, passing through the focus point",
         "Historique / courbes en V – tournez UN SEUL réglage lentement, en passant par le point de netteté",
         "Storico / curve a V – ruota UNA SOLA regolazione lentamente, passando per il punto di fuoco"),
    "tempo desde 'Zerar' (s)":
        ("time since 'Reset history' (s)",
         "temps depuis « Remettre à zéro » (s)",
         "tempo da 'Azzera storico' (s)"),
    "Sem medidas ainda":
        ("No measurements yet",
         "Pas encore de mesures",
         "Ancora nessuna misura"),
    "pySolex-Foccus: foco e alinhamento do Sol'Ex":
        ("pySolex-Foccus: Sol'Ex focus and alignment",
         "pySolex-Foccus : mise au point et alignement du Sol'Ex",
         "pySolex-Foccus: messa a fuoco e allineamento del Sol'Ex"),
}


def tr(s):
    """Text in the current language (Portuguese is the key itself)."""
    if _LANG[0] == "pt" or s not in TR:
        return s
    return TR[s][{"fr": 1, "it": 2}.get(_LANG[0], 0)]


def isfin(v):
    return v is not None and not (isinstance(v, float) and (math.isnan(v) or math.isinf(v)))


# ---------------------------------------------------------------- FITS
def read_fits(path, crop=0):
    """Lê FITS 2D (8/16/32 bits ou float). Retorna (lista de linhas, valor máximo).
    crop > 0: devolve só `crop` linhas centradas na linha mais escura (núcleo Hα) ou,
    se crop < 0, na mais clara (linha da fenda na ordem 0) - muito mais rápido em quadro inteiro."""
    with open(path, "rb") as fh:
        data = fh.read()
    hdr = {}
    pos = 0
    end = False
    while not end:
        block = data[pos:pos + 2880]
        if len(block) < 2880:
            raise ValueError(tr("FITS truncado"))
        pos += 2880
        for k in range(36):
            card = block[k * 80:(k + 1) * 80].decode("ascii", "replace")
            key = card[:8].strip()
            if key == "END":
                end = True
                break
            if card[8:10] == "= ":
                hdr[key] = card[10:].split("/")[0].strip().strip("'").strip()
    bitpix = int(hdr["BITPIX"])
    nx = int(hdr["NAXIS1"])
    ny = int(hdr["NAXIS2"])
    nplanes = int(hdr.get("NAXIS3", "1")) if int(hdr["NAXIS"]) >= 3 else 1
    bz = float(hdr.get("BZERO", "0"))
    bs = float(hdr.get("BSCALE", "1"))
    code = {8: "B", 16: "h", 32: "i", -32: "f", -64: "d"}[bitpix]
    nb = abs(bitpix) // 8
    npx = nx * ny
    vals = struct.unpack(">%d%s" % (npx, code), data[pos:pos + npx * nb])
    if nplanes > 1:                                   # cor: média dos planos
        acc = list(vals)
        for pl in range(1, nplanes):
            off = pos + pl * npx * nb
            v2 = struct.unpack(">%d%s" % (npx, code), data[off:off + npx * nb])
            acc = [a + b for a, b in zip(acc, v2)]
        vals = [a / float(nplanes) for a in acc]
    j0, j1 = 0, ny
    if crop and ny > abs(crop) + 10:
        h = abs(crop)
        a, b = nx // 4, 3 * nx // 4               # metade central da largura
        rm = [sum(vals[j * nx + a:j * nx + b]) for j in range(ny)]
        k = 2
        rs = [sum(rm[max(0, j - k):j + k + 1]) / float(len(rm[max(0, j - k):j + k + 1])) for j in range(ny)]
        if crop > 0:
            lit = max(rs)
            cand = [j for j in range(ny) if rs[j] > 0.15 * lit]   # só onde há espectro
            jc = min(cand, key=lambda j: rs[j]) if cand else ny // 2
        else:
            jc = max(range(ny), key=lambda j: rs[j])
        j0 = max(0, min(ny - h, jc - h // 2))
        j1 = j0 + h
    rows = []
    for j in range(j0, j1):
        r = vals[j * nx:(j + 1) * nx]
        rows.append([v * bs + bz for v in r])
    maxval = 255.0 if bitpix == 8 else 65535.0
    if bitpix < 0:
        maxval = max(max(r) for r in rows)
    return rows, maxval


# ---------------------------------------------------------------- utilitários numéricos
def gsmooth(a, s):
    """Suavização gaussiana 1D (bordas replicadas)."""
    if s <= 0:
        return list(a)
    r = int(3 * s + 0.5)
    k = [math.exp(-0.5 * (i / float(s)) ** 2) for i in range(-r, r + 1)]
    sk = sum(k)
    k = [v / sk for v in k]
    n = len(a)
    ext = [a[0]] * r + list(a) + [a[-1]] * r
    out = [0.0] * n
    for i in range(n):
        acc = 0.0
        seg = ext[i:i + 2 * r + 1]
        for w, v in zip(k, seg):
            acc += w * v
        out[i] = acc
    return out


def boxmax(a, size):
    h = size // 2
    n = len(a)
    return [max(a[max(0, i - h):min(n, i + h + 1)]) for i in range(n)]


def medfilt(a, size):
    h = size // 2
    n = len(a)
    out = []
    for i in range(n):
        w = sorted(a[max(0, i - h):min(n, i + h + 1)])
        out.append(w[len(w) // 2])
    return out


def percentile(a, q):
    s = sorted(a)
    if not s:
        return NAN
    k = (len(s) - 1) * q / 100.0
    f = int(math.floor(k))
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def median(a):
    a = [v for v in a if isfin(v)]
    return percentile(a, 50) if a else NAN


def solve3(M, v):
    """Resolve sistema 3x3 (Cramer)."""
    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    d = det(M)
    if abs(d) < 1e-30:
        return None
    out = []
    for c in range(3):
        m2 = [list(r) for r in M]
        for r in range(3):
            m2[r][c] = v[r]
        out.append(det(m2) / d)
    return out


def polyfit2(xs, ys):
    """Ajuste y = c0 + c1 x + c2 x² por mínimos quadrados. Retorna [c0, c1, c2]."""
    n = len(xs)
    if n < 3:
        return None
    xm = sum(xs) / n
    X = [x - xm for x in xs]                         # centrado para estabilidade
    s = [sum(x ** k for x in X) for k in range(5)]
    t = [sum(y * x ** k for x, y in zip(X, ys)) for k in range(3)]
    M = [[s[0], s[1], s[2]], [s[1], s[2], s[3]], [s[2], s[3], s[4]]]
    c = solve3(M, t)
    if c is None:
        return None
    # volta para x não centrado
    a0, a1, a2 = c
    return [a0 - a1 * xm + a2 * xm * xm, a1 - 2 * a2 * xm, a2]


def pval(c, x):
    return c[0] + c[1] * x + c[2] * x * x


def linfit(xs, ys):
    n = len(xs)
    xm = sum(xs) / n
    ym = sum(ys) / n
    sxx = sum((x - xm) ** 2 for x in xs)
    if sxx == 0:
        return 0.0, ym
    sl = sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / sxx
    return sl, ym - sl * xm


def interp_at(col, y):
    n = len(col)
    if y <= 0:
        return col[0]
    if y >= n - 1:
        return col[-1]
    i = int(y)
    f = y - i
    return col[i] * (1 - f) + col[i + 1] * f


def dip_width(p, center, win, search=4, unit=False):
    """Largura a meia profundidade (px) de uma linha/risco escuro, com contínuo linear local.
    Retorna dict(pos, fwhm, depth) ou None."""
    n = len(p)
    c = int(round(center))
    lo, hi = c - win, c + win
    if lo < 0 or hi > n - 1:
        return None
    if unit:
        cl = cr = 1.0                                 # perfil já dividido pelo contínuo (envelope)
    else:
        cl = sum(p[lo:lo + 3]) / 3.0
        cr = sum(p[hi - 2:hi + 1]) / 3.0
    if cl <= 0 or cr <= 0:
        return None

    def q(i):
        return p[i] / (cl + (cr - cl) * (i - lo) / float(hi - lo))
    a, b = max(lo + 2, c - search), min(hi - 2, c + search)
    im = min(range(a, b + 1), key=q)
    if im <= lo + 1 or im >= hi - 1:
        return None
    y0, y1, y2 = q(im - 1), q(im), q(im + 1)
    den = y0 - 2 * y1 + y2
    d = 0.5 * (y0 - y2) / den if den > 0 else 0.0
    d = max(-0.5, min(0.5, d))
    qmin = y1 - 0.25 * (y0 - y2) * d
    depth = 1 - qmin
    if depth <= 0:
        return None
    half = 1 - depth / 2.0
    xl = None
    for i in range(im, lo, -1):                       # cruzamento à esquerda
        if q(i - 1) >= half:
            qa, qb = q(i - 1), q(i)
            xl = (i - 1) + (qa - half) / (qa - qb) if qa != qb else i - 0.5
            break
    xr = None
    for i in range(im, hi):                           # cruzamento à direita
        if q(i + 1) >= half:
            qa, qb = q(i), q(i + 1)
            xr = i + (half - qa) / (qb - qa) if qb != qa else i + 0.5
            break
    if xl is None or xr is None:
        return None
    return dict(pos=im + d, fwhm=xr - xl, depth=depth)


def best_dip(prof, rel, center, win):
    """Largura da linha: contínuo local (bordas da janela); se as bordas caírem dentro de
    outras linhas (floresta de linhas), usa o perfil normalizado pelo envelope."""
    r1 = dip_width(prof, center, win) or dip_width(prof, center, 2 * win, search=6)
    r2 = dip_width(rel, center, win, unit=True)
    if r1 and r1["fwhm"] > 1.0 and (r2 is None or r1["depth"] >= 0.6 * r2["depth"]):
        return r1
    return r2


def local_minima(a, halfwin, min_depth):
    """Índices de mínimos locais com profundidade mínima em relação ao máximo vizinho."""
    n = len(a)
    out = []
    for i in range(1, n - 1):
        if a[i] <= a[i - 1] and a[i] < a[i + 1]:
            lo, hi = max(0, i - halfwin), min(n, i + halfwin + 1)
            ref = min(max(a[lo:i + 1]), max(a[i:hi]))
            if ref - a[i] >= min_depth * ref:
                out.append(i)
    return out


def peak_width(p, center, win, search=4):
    """Largura a meia altura (px) de um pico CLARO sobre fundo linear local (ordem 0)."""
    n = len(p)
    c = int(round(center))
    lo, hi = c - win, c + win
    if lo < 0 or hi > n - 1:
        return None
    q = [-v for v in p]
    bl = sum(q[lo:lo + 3]) / 3.0
    br = sum(q[hi - 2:hi + 1]) / 3.0
    # converte em "linha de absorção" positiva: fundo + (fundo - sinal)
    base = [bl + (br - bl) * (i - lo) / float(hi - lo) for i in range(n)]
    pk = max(p[max(lo, c - search):min(hi, c + search) + 1])
    bg = -0.5 * (bl + br)
    amp = pk - bg
    if amp <= 0:
        return None
    a, b = max(lo + 1, c - search), min(hi - 1, c + search)
    im = max(range(a, b + 1), key=lambda i: p[i])
    y0, y1, y2 = p[im - 1], p[im], p[im + 1]
    den = y0 - 2 * y1 + y2
    d = 0.5 * (y0 - y2) / den if den < 0 else 0.0
    d = max(-0.5, min(0.5, d))
    top = y1 - 0.25 * (y0 - y2) * d
    half = bg + 0.5 * (top - bg)
    xl = xr = None
    for i in range(im, lo, -1):
        if p[i - 1] <= half:
            xl = (i - 1) + (half - p[i - 1]) / (p[i] - p[i - 1]) if p[i] != p[i - 1] else i - 0.5
            break
    for i in range(im, hi):
        if p[i + 1] <= half:
            xr = i + (p[i] - half) / (p[i] - p[i + 1]) if p[i] != p[i + 1] else i + 0.5
            break
    if xl is None or xr is None:
        return None
    return dict(pos=im + d, fwhm=xr - xl, depth=(top - bg) / (top + 1e-9))


# ---------------------------------------------------------------- óptica
def optics(cfg):
    """Escalas do Sol'Ex. beta = ângulo de difração (braço da câmera); 38° confere com a
    dispersão medida em 20/11/2026 (0,126 Å/px em bin 2x2)."""
    pix_mm = cfg["pixel_um"] * cfg["binning"] * 1e-3
    mag = cfg["f_cam"] / cfg["f_col"]
    beta = math.radians(cfg["beta_deg"])
    sin_a = cfg["grooves"] * 6.5628e-4 - math.sin(beta)          # m·G·λ = sen α + sen β (Hα)
    alpha = math.asin(max(-1.0, min(1.0, sin_a)))
    disp = math.cos(beta) / (cfg["grooves"] * cfg["f_cam"]) * 1e7 * pix_mm
    anam = math.cos(alpha) / math.cos(beta)                      # ampliação anamórfica da rede
    slit_px = cfg["slit_um"] * 1e-3 * mag * anam / pix_mm
    intr_px = 0.06 / disp
    floor = math.sqrt(slit_px ** 2 + intr_px ** 2 + 0.46)
    floor = max(floor, 2.0)       # abaixo de ~2 px a linha está subamostrada (bin 2x2: ~1,2 px teórico)
    scale = 206265.0 * pix_mm / (cfg["f_tel"] * mag)
    slit0 = math.sqrt((cfg["slit_um"] * 1e-3 * mag / pix_mm) ** 2 + 0.46)   # ordem 0: sem anamorfose
    return dict(disp=disp, slit_px=slit_px, line_floor=floor, slit0_px=slit0, scale=scale,
                seeing_px=cfg["seeing_arcsec"] / scale)


# ---------------------------------------------------------------- borda do Sol
def limb_edge(S):
    """Sharpest edge of the Sun along the slit, searched only between 32% and 78% of the frame width (the ends of
    the slit are vignetted). Returns dict(x, w, fwhm) or None."""
    nx = len(S)
    Sg = gsmooth(medfilt(S, 11), 1.0)            # mediana remove riscos de poeira
    lo, hi2 = max(1, int(0.32 * nx)), min(nx - 1, int(0.78 * nx))
    if hi2 - lo <= 20:
        return None
    g = [0.5 * (Sg[j + 1] - Sg[j - 1]) for j in range(lo, hi2)]
    k = max(range(len(g)), key=lambda j: abs(g[j]))
    sgn = 1 if g[k] > 0 else -1                   # +1: escuro à esquerda
    smax = abs(g[k])
    k += lo
    i_out = median([Sg[min(max(k - sgn * d, 0), nx - 1)] for d in range(90, 150)])
    i_in = median([Sg[min(max(k + sgn * d, 0), nx - 1)] for d in range(90, 150)])
    if not (smax > 0 and i_out < 0.6 * i_in):     # tolera névoa (luz espalhada até 60%)
        return None
    w = 2 * (Sg[k] - i_out) / smax
    if not 0 < w / 1.0645 < 80:
        return None
    return dict(x=k, w=w, fwhm=math.sqrt(max((w / 1.0645) ** 2 - 2.3548 ** 2, 0.25)))


def quick_limb(rows, maxval):
    """Limb width in one frame, from the continuum rows only (used by the autofocus).
    Returns (width in px or NaN, saturated fraction, peak)."""
    if len(rows) > len(rows[0]):
        rows = [list(c) for c in zip(*rows)]
    n = len(rows[0])
    a, b = n // 4, 3 * n // 4
    lev = [sum(r[a:b]) for r in rows]
    lim = percentile(lev, 50)
    sel = [r for r, v in zip(rows, lev) if v >= lim]
    S = [sum(v) / float(len(sel)) for v in zip(*sel)]
    smp = [v for r in rows[::3] for v in r[::2]]
    sat = sum(1 for v in smp if v >= 0.985 * maxval) / float(len(smp))
    L = limb_edge(S)
    return (L["fwhm"] if L else NAN), sat, percentile(smp[::5], 99.9)


def autofocus_result(pos, wid):
    """Best focuser position from the sweep. Returns (kind, position):
    'ok'   minimum inside the range;  'edge' best point at one end (repeat from there);
    'flat' the width hardly changes;  'lost' too few points with a visible limb."""
    pts = [(float(p), w) for p, w in zip(pos, wid) if isfin(w)]
    if len(pts) < max(6, int(0.6 * len(pos))):
        return "lost", None
    ps, ws = [p for p, _w in pts], [w for _p, w in pts]
    sm = gsmooth(ws, 0.7)
    i = min(range(len(sm)), key=lambda k: sm[k])
    if max(sm) < 1.25 * min(sm):
        return "flat", None
    if i < 2 or i > len(sm) - 3:
        return "edge", ps[i]
    p0, st = ps[i], max(1.0, abs(ps[-1] - ps[0]) / (len(ps) - 1))
    v = vfit([(p - p0) / st for p in ps], ws)
    if v is not None and abs(v[2]) <= 2.0:        # the fit must agree with the lowest points
        return "ok", p0 + v[2] * st
    c = polyfit2([-1.0, 0.0, 1.0], [sm[i - 1], sm[i], sm[i + 1]])
    d = -c[1] / (2 * c[2]) if c is not None and c[2] > 0 else 0.0
    return "ok", p0 + max(-1.0, min(1.0, d)) * st


# ---------------------------------------------------------------- análise de um quadro
class Analyzer(object):
    def __init__(self, cfg):
        self.cfg = cfg
        self.ref_offsets = None
        self.history = []
        self.t0 = None
        self.best = None
        self.best_limb = None

    def reset(self):
        self.history = []
        self.t0 = None
        self.best = None
        self.best_limb = None

    def measure(self, rows, maxval, t):
        o = optics(self.cfg)
        if len(rows) > len(rows[0]):                  # espectro girado: transpõe
            rows = [list(c) for c in zip(*rows)]
        ny, nx = len(rows), len(rows[0])
        m = dict(ok=False, msgs=[], ny=ny, nx=nx, maxval=maxval)
        flat = [v for r in rows for v in r]
        hi = percentile(flat[::7], 99.9)
        m["peak"] = hi
        lim = 0.985 * maxval
        m["sat"] = sum(1 for v in flat[::3] if v >= lim) / float(len(flat[::3]))
        cols = list(zip(*rows))
        colm = [sum(c) / ny for c in cols]
        colf = medfilt(colm, 9)
        thr = 0.5 * percentile(colf, 95)
        lit = [j for j in range(nx) if colf[j] > thr]
        if not lit:
            m["msgs"].append("Sem espectro reconhecível: o Sol está na fenda? Verifique a exposição.")
            return m
        x0, x1 = lit[0], lit[-1]
        m["band"] = (x0, x1)
        if x1 - x0 < 60 or hi < 0.02 * maxval:
            m["msgs"].append("Sem espectro reconhecível: o Sol está na fenda? Verifique a exposição.")
            return m
        xa, xb = x0 + (x1 - x0) // 10, x1 - (x1 - x0) // 10
        p0 = gsmooth([sum(r[xa:xb]) for r in rows], 2)
        yH0 = min(range(ny), key=lambda i: p0[i])
        win = max(8, ny // 6)

        # --- 'smile': posição do núcleo por blocos de colunas
        step = 16
        mm = (x1 - x0) // 12
        xs, ys = [], []
        for x in range(x0 + mm, x1 - mm - step, step):
            colb = gsmooth([sum(r[x:x + step]) for r in rows], 2)
            lo, hi2 = max(0, yH0 - win), min(ny, yH0 + win + 1)
            i = min(range(lo, hi2), key=lambda k: colb[k])
            if 1 <= i < ny - 1:
                a, b, c = colb[i - 1], colb[i], colb[i + 1]
                den = a - 2 * b + c
                yy = i + (0.5 * (a - c) / den if den != 0 else 0)
            else:
                yy = float(i)
            xs.append(x + step / 2.0)
            ys.append(yy)
        poly = polyfit2(xs, ys) if len(xs) >= 4 else None
        if poly is not None:
            res = [abs(pval(poly, x) - y) for x, y in zip(xs, ys)]
            mr = median(res)
            keep = [k for k in range(len(xs)) if res[k] < 3 * mr + 0.5]
            if len(keep) >= 4:
                poly = polyfit2([xs[k] for k in keep], [ys[k] for k in keep]) or poly
        if poly is None:
            poly = [float(yH0), 0.0, 0.0]
        xc = 0.5 * (x0 + x1)
        yref = pval(poly, xc)
        m["poly"], m["xc"], m["yH"] = poly, xc, yref

        # --- perfil espectral retificado (+ 5 segmentos ao longo da fenda)
        cstep = max(1, (xb - xa) // 300)
        prof = [0.0] * ny
        nseg = 5
        segp = [[0.0] * ny for _ in range(nseg)]
        segn = [0] * nseg
        ncol = 0
        yy_ = range(ny)
        for x in range(xa, xb, cstep):
            sh = pval(poly, x) - yref
            col = cols[x]
            vals = [interp_at(col, y + sh) for y in yy_]
            for k in yy_:
                prof[k] += vals[k]
            sg = min(nseg - 1, (x - xa) * nseg // max(1, xb - xa))
            sp = segp[sg]
            for k in yy_:
                sp[k] += vals[k]
            segn[sg] += 1
            ncol += 1
        prof = [v / ncol for v in prof]
        env = gsmooth(boxmax(gsmooth(prof, 1), max(15, ny // 5)), max(3, ny / 25.0))
        rel = [p / (e + 1e-9) for p, e in zip(prof, env)]
        m["prof"], m["rel"] = prof, rel
        iy = int(round(min(max(yref, 0), ny - 1)))
        m["core_depth"] = 1 - rel[iy]

        # --- linhas finas de referência
        W = int(min(30, max(8, 3 * o["line_floor"] + 6)))
        core_half = max(3 * o["line_floor"], 0.4 / o["disp"])
        if self.ref_offsets is None:
            rs = gsmooth(rel, 0.7)
            cands = []
            for y in local_minima(rs, W, 0.03):
                if abs(y - yref) < core_half or y < W + 1 or y > ny - W - 2:
                    continue
                r = best_dip(prof, rel, y, W)
                if r and r["depth"] > 0.03 and 0.6 * o["line_floor"] < r["fwhm"] < 0.2 * ny:
                    cands.append(r)
            cands.sort(key=lambda r: r["fwhm"])
            if cands:
                self.ref_offsets = [c["pos"] - yref for c in cands[:3]]
        lines = []
        if self.ref_offsets:
            for off in self.ref_offsets:
                r = best_dip(prof, rel, yref + off, W)
                if r and r["depth"] > 0.015 and r["fwhm"] > 0.6 * o["line_floor"]:
                    lines.append(r)
        m["lines"] = lines
        m["line_fwhm"] = median([r["fwhm"] for r in lines]) if lines else NAN

        seg = []
        if lines:
            best = sorted(lines, key=lambda r: r["fwhm"])[len(lines) // 2]   # linha mediana
            for s in range(nseg):
                if segn[s] == 0:
                    seg.append(NAN)
                    continue
                sp = [v / segn[s] for v in segp[s]]
                envs = gsmooth(boxmax(gsmooth(sp, 1), max(15, ny // 5)), max(3, ny / 25.0))
                spr = [a / (b + 1e-9) for a, b in zip(sp, envs)]
                r = best_dip(sp, spr, best["pos"], W)
                seg.append(r["fwhm"] if (r and r["fwhm"] > 0.6 * o["line_floor"]) else NAN)
        m["seg"] = seg

        # --- linhas de contínuo -> perfil espacial
        cont = [k for k in range(ny) if rel[k] > 0.92 and abs(k - yref) > core_half]
        if len(cont) < 8:
            cont = sorted(range(ny), key=lambda k: prof[k])[-max(8, ny // 4):]
            cont.sort()
        half = len(cont) // 2

        def spatial(idx):
            sel = [rows[k] for k in idx]
            nn = float(len(sel))
            return [sum(v) / nn for v in zip(*sel)]
        S = spatial(cont)
        SA, SB = spatial(cont[:half]), spatial(cont[half:])
        m["spatial"] = S

        # --- poeira na fenda
        dust = []
        margin = 30
        if x1 - x0 > 2 * margin + 40:
            sm = gsmooth(S, 20)
            relS = [a / (b + 1e-9) for a, b in zip(S, sm)]
            smA, smB = gsmooth(SA, 20), gsmooth(SB, 20)
            relA = [a / (b + 1e-9) for a, b in zip(SA, smA)]
            relB = [a / (b + 1e-9) for a, b in zip(SB, smB)]
            d1 = [relS[j + 1] - relS[j] for j in range(x0 + margin, x1 - margin)]
            md = sum(d1) / len(d1)
            noise = math.sqrt(sum((v - md) ** 2 for v in d1) / len(d1)) / math.sqrt(2)
            prom = max(0.02, 5 * noise)
            for x in local_minima(relS, 20, prom):
                if not (x0 + margin < x < x1 - margin):
                    continue
                dd = 1 - relS[x]
                dA = 1 - min(relA[x - 1:x + 2])
                dB = 1 - min(relB[x - 1:x + 2])
                if dA < 0.4 * dd or dB < 0.4 * dd:
                    continue
                r = dip_width(relS, x, 15)
                if r and r["fwhm"] > 1.2 and r["depth"] > 0.8 * prom:
                    dust.append(r)
        m["dust"] = dust
        m["dust_fwhm"] = median([r["fwhm"] for r in dust]) if dust else NAN

        # --- borda do limbo
        # Procurada só na região central do sensor (32%–78% da largura), para não confundir
        # com a vinheta das pontas da fenda. Para focar o telescópio, ponha o limbo no meio.
        L0 = limb_edge(S)
        limbs = [L0] if L0 else []
        m["limbs"] = limbs
        m["limb_fwhm"] = limbs[0]["fwhm"] if limbs else NAN

        m["ok"] = True
        if self.t0 is None:
            self.t0 = t
        self.history.append(dict(t=t - self.t0, line=m["line_fwhm"], dust=m["dust_fwhm"],
                                 limb=m["limb_fwhm"]))
        if isfin(m["limb_fwhm"]) and (self.best_limb is None or m["limb_fwhm"] < self.best_limb["fwhm"]):
            norm = median(S[x0:x1]) or 1.0
            self.best_limb = dict(fwhm=m["limb_fwhm"], x=limbs[0]["x"], spatial=[v / norm for v in S])
        if isfin(m["line_fwhm"]) and (self.best is None or m["line_fwhm"] <= self.best["line_fwhm"]):
            norm = median(S[x0:x1]) or 1.0
            self.best = dict(line_fwhm=m["line_fwhm"], rel=list(rel), spatial=[v / norm for v in S])
        return m

    # ------------------------------------------------------------ ordem 0 (imagem da fenda)
    def measure_order0(self, rows, maxval, t):
        """Rede em ordem 0: a fenda aparece como linha CLARA. Mede a espessura da linha
        (eixo espectral) e a largura dos entalhes de poeira (eixo da fenda)."""
        o = optics(self.cfg)
        if len(rows) > len(rows[0]):
            rows = [list(c) for c in zip(*rows)]
        ny, nx = len(rows), len(rows[0])
        m = dict(ok=False, msgs=[], ny=ny, nx=nx, maxval=maxval, order0=True,
                 lines=[], dust=[], limbs=[], limb_fwhm=NAN, core_depth=0.0, seg=[])
        flat = [v for r in rows for v in r]
        m["peak"] = percentile(flat[::5], 99.9)
        lim = 0.985 * maxval
        m["sat"] = sum(1 for v in flat[::3] if v >= lim) / float(len(flat[::3]))
        cols = list(zip(*rows))
        rowm = [sum(r) / nx for r in rows]
        bgv = median(rowm)
        y0 = max(range(ny), key=lambda k: rowm[k])
        if rowm[y0] - bgv < 0.05 * maxval * 0.1 or m["peak"] < 0.02 * maxval:
            m["msgs"].append("Linha da fenda não encontrada: gire a rede até a ordem 0 "
                             "(linha clara contínua) e confira a exposição.")
            return m
        # extensão iluminada ao longo da fenda
        colpk = [max(c[max(0, y0 - 6):y0 + 7]) for c in cols]
        thr = bgv + 0.3 * (percentile(colpk, 95) - bgv)
        lit = [j for j in range(nx) if colpk[j] > thr]
        if len(lit) < 60:
            m["msgs"].append("Linha da fenda muito curta ou fraca.")
            return m
        x0, x1 = lit[0], lit[-1]
        m["band"] = (x0, x1)
        # posição da linha por blocos (inclinação/curvatura da imagem da fenda)
        step = 16
        xs, ys = [], []
        for x in range(x0 + 20, x1 - 20 - step, step):
            pr = [sum(r[x:x + step]) for r in rows]
            i = max(range(max(0, y0 - 15), min(ny, y0 + 16)), key=lambda k: pr[k])
            if 1 <= i < ny - 1:
                a, b, c = pr[i - 1], pr[i], pr[i + 1]
                den = a - 2 * b + c
                yy = i + (0.5 * (a - c) / den if den != 0 else 0)
            else:
                yy = float(i)
            xs.append(x + step / 2.0)
            ys.append(yy)
        poly = polyfit2(xs, ys) if len(xs) >= 4 else None
        if poly is None:
            poly = [float(y0), 0.0, 0.0]
        xc = 0.5 * (x0 + x1)
        yref = pval(poly, xc)
        m["poly"], m["xc"], m["yH"] = poly, xc, yref
        xa, xb = x0 + (x1 - x0) // 10, x1 - (x1 - x0) // 10
        cstep = max(1, (xb - xa) // 300)
        prof = [0.0] * ny
        nseg = 5
        segp = [[0.0] * ny for _ in range(nseg)]
        segn = [0] * nseg
        ncol = 0
        for x in range(xa, xb, cstep):
            sh = pval(poly, x) - yref
            vals = [interp_at(cols[x], y + sh) for y in range(ny)]
            for k in range(ny):
                prof[k] += vals[k]
            sg = min(nseg - 1, (x - xa) * nseg // max(1, xb - xa))
            for k in range(ny):
                segp[sg][k] += vals[k]
            segn[sg] += 1
            ncol += 1
        prof = [v / ncol for v in prof]
        pmax = max(prof)
        m["prof"] = prof
        m["rel"] = [v / (pmax + 1e-9) for v in prof]
        W = int(min(40, max(10, 3 * o["slit0_px"] + 8)))
        r = peak_width(prof, yref, W) or peak_width(prof, yref, 2 * W, search=6)
        if r:
            m["lines"] = [r]
        m["line_fwhm"] = r["fwhm"] if r else NAN
        seg = []
        for k in range(nseg):
            if segn[k] == 0:
                seg.append(NAN)
                continue
            sp = [v / segn[k] for v in segp[k]]
            rr = peak_width(sp, yref, W) or peak_width(sp, yref, 2 * W, search=6)
            seg.append(rr["fwhm"] if rr else NAN)
        m["seg"] = seg
        # perfil ao longo da fenda, somando as linhas da imagem da fenda
        hw = max(2, int(round((m["line_fwhm"] if isfin(m["line_fwhm"]) else 6) * 1.2)))
        S = [0.0] * nx
        for x in range(nx):
            yc = pval(poly, x)
            acc = 0.0
            for dy in range(-hw, hw + 1):
                acc += interp_at(cols[x], yc + dy)
            S[x] = acc
        m["spatial"] = S
        dust = []
        margin = 30
        if x1 - x0 > 2 * margin + 40:
            relS = [a / (b + 1e-9) for a, b in zip(S, gsmooth(S, 20))]
            d1 = [relS[j + 1] - relS[j] for j in range(x0 + margin, x1 - margin)]
            md = sum(d1) / len(d1)
            noise = math.sqrt(sum((v - md) ** 2 for v in d1) / len(d1)) / math.sqrt(2)
            prom = max(0.02, 5 * noise)
            for x in local_minima(relS, 20, prom):
                if x0 + margin < x < x1 - margin:
                    rr = dip_width(relS, x, 15)
                    if rr and rr["fwhm"] > 1.2 and rr["depth"] > 0.8 * prom:
                        dust.append(rr)
        m["dust"] = dust
        m["dust_fwhm"] = median([d["fwhm"] for d in dust]) if dust else NAN
        m["ok"] = True
        if self.t0 is None:
            self.t0 = t
        self.history.append(dict(t=t - self.t0, line=m["line_fwhm"], dust=m["dust_fwhm"], limb=NAN))
        if isfin(m["line_fwhm"]) and (self.best is None or m["line_fwhm"] <= self.best["line_fwhm"]):
            norm = median(S[x0:x1]) or 1.0
            self.best = dict(line_fwhm=m["line_fwhm"], rel=list(m["rel"]), spatial=[v / norm for v in S])
        return m

    def series(self, key):
        t = [h["t"] for h in self.history]
        v = [h[key] for h in self.history]
        return t, v

    def best_seen(self, key):
        v = [x for x in self.series(key)[1] if isfin(x)]
        return percentile(v, 10) if len(v) >= 3 else NAN


def vfit(t, w):
    """Curva em V hiperbólica w² = a² + b²(t - t0)²: ajuste quadrático de w² (linear!).
    Retorna (a, b, t0) ou None se a varredura não passou pelo mínimo."""
    pts = [(x, y) for x, y in zip(t, w) if isfin(y)]
    if len(pts) < 8:
        return None
    ts = [p[0] for p in pts]
    ws = [p[1] for p in pts]
    sm = gsmooth(ws, 1)
    i = min(range(len(sm)), key=lambda k: sm[k])
    if i < 2 or i > len(sm) - 3:
        return None
    for it in range(2):
        c = polyfit2(ts, [y * y for y in ws])
        if c is None or c[2] <= 0:
            return None
        t0 = -c[1] / (2 * c[2])
        a2 = c[0] - c[1] ** 2 / (4 * c[2])
        a = math.sqrt(max(a2, 0.01))
        b = math.sqrt(c[2])
        if it == 0:                                   # rejeita pontos discrepantes
            r = [abs(y - math.sqrt(a * a + (b * (x - t0)) ** 2)) for x, y in zip(ts, ws)]
            mr = median(r)
            keep = [k for k in range(len(ts)) if r[k] < 3 * mr + 1e-9]
            if len(keep) >= 8:
                ts = [ts[k] for k in keep]
                ws = [ws[k] for k in keep]
    if not (min(ts) <= t0 <= max(ts)) or max(ws) < 1.3 * a:
        return None
    return (a, b, t0)


def diagnose(m, an):
    o = optics(an.cfg)
    out = []
    if not m.get("ok"):
        return [("erro", tr(s)) for s in m["msgs"]], {}
    ind = {}
    if m["sat"] > 0.002:
        out.append(("erro", tr("Saturado (%.1f%% dos pixels): reduza exposição ou ganho.") % (100 * m["sat"])))
    elif m["peak"] < 0.15 * m["maxval"]:
        out.append(("aviso", tr("Sinal fraco (pico %.0f%% da escala): aumente exposição ou ganho.")
                    % (100 * m["peak"] / m["maxval"])))
    L, D, B = m["line_fwhm"], m["dust_fwhm"], m["limb_fwhm"]
    nh = len(an.history)
    if m["peak"] < 0.08 * m["maxval"]:
        # com tão poucos níveis de cinza, poeira, limbo e inclinação dão falsos alarmes
        out.append(("erro", tr("Sinal insuficiente para diagnosticar o foco: só a largura das linhas "
                            "é mostrada. Ajuste exposição/ganho até o contínuo ficar em 60–70% "
                            "do histograma.")))
        if isfin(L):
            out.append(("info", tr("Linhas finas: %.2f px (limite teórico %.2f px).") % (L, o["line_floor"])))
        return out, {}
    floor = o["line_floor"]
    ry = float("inf")
    if not isfin(L):
        out.append(("erro", tr("Linhas finas não encontradas: o foco da câmera está muito longe. "
                            "Gire o foco da câmera até aparecerem linhas escuras finas.")))
    else:
        Lb = an.best_seen("line")
        ref = max(floor, Lb) if (nh >= 6 and isfin(Lb)) else 1.4 * floor
        ry = L / ref
    rx = NAN
    if isfin(D):
        Db = an.best_seen("dust")
        dref = max(1.5, Db) if (nh >= 6 and isfin(Db)) else 2.2
        rx = D / dref
    et = NAN
    if isfin(B):
        sp = D if isfin(D) else (L if isfin(L) else 0.0)
        et = math.sqrt(max(B ** 2 - sp ** 2 - o["seeing_px"] ** 2, 0))
    seg = [s for s in m["seg"] if isfin(s)]
    tilt = NAN
    if len(seg) >= 4:
        ks = [k for k, s in enumerate(m["seg"]) if isfin(s)]
        sl, _ = linfit(ks, seg)
        sl *= (len(m["seg"]) - 1)
        tilt = sl / (sum(seg) / len(seg))
    msgs = []
    if (isfin(tilt) and m["sat"] <= 0.02 and abs(tilt) > 0.2 and max(seg) - min(seg) > 0.8 and min(seg) < 2.0 * floor
            and min(seg) > 0.8 * floor):
        lado = tr("direita") if tilt > 0 else tr("esquerda")
        msgs.append(("aviso", tr("Linhas finas num extremo da fenda e largas à %s → câmera/objetiva "
                              "INCLINADA em relação ao espectro.") % lado))
    if isfin(L):
        if isfin(rx):
            if ry > 1.4 and rx > 1.3:
                msgs.append(("aviso", tr("Linhas E poeira borradas → ajuste o FOCO DA CÂMERA.")))
            elif ry > 1.4 and rx <= 1.15:
                msgs.append(("aviso", tr("Linhas borradas, poeira nítida → foco da câmera no foco 'sagital'. "
                                      "Faça a varredura do foco da câmera: se os mínimos não coincidirem, "
                                      "é o COLIMADOR.")))
            elif ry <= 1.25 and rx > 1.3:
                msgs.append(("aviso", tr("Linhas nítidas, poeira borrada → ASTIGMATISMO: a fenda não está "
                                      "no foco da lente colimadora. Ajuste o COLIMADOR.")))
        elif ry > 1.4:
            msgs.append(("aviso", tr("Linhas espectrais borradas → ajuste o FOCO DA CÂMERA.")))
    if isfin(et) and et > 3.0 and et > 0.5 * B and (not isfin(rx) or rx < 1.3) and ry < 1.4:
        msgs.append(("aviso", tr("Espectrógrafo nítido, limbo borrado → ajuste o FOCO DO TELESCÓPIO "
                              "(a turbulência também alarga o limbo).")))
    tL, vL = an.series("line")
    tD, vD = an.series("dust")
    pL, pD = vfit(tL, vL), vfit(tD, vD)
    ind["vL"], ind["vD"] = pL, pD
    if pL and pD:
        td = 0.5 * (math.sqrt(3) * pL[0] / pL[1] + math.sqrt(3) * pD[0] / pD[1])
        sep = abs(pL[2] - pD[2]) / (td + 1e-9)
        ind["sep"] = sep
        if sep > 0.5:
            msgs.append(("aviso", tr("Varredura: mínimos das linhas e da poeira em pontos diferentes "
                                  "(separação = %.1f× a profundidade de foco) → ajuste o COLIMADOR.") % sep))
        else:
            msgs.append(("ok", tr("Varredura: mínimos das linhas e da poeira coincidem → colimador OK.")))
    if not isfin(D) and isfin(L):
        msgs.append(("info", tr("Sem riscos de poeira na fenda: não é possível avaliar o colimador. "
                             "Se ele já estava ajustado, não mexa nele.")))
    if not isfin(B):
        msgs.append(("aviso", tr("Para focar o telescópio, traga a borda do Sol para perto do meio do quadro: "
                             "agora não há borda para medir.")))
    if len(m["lines"]) < 2:
        msgs.append(("info", tr("Poucas linhas finas no quadro: use uma ROI mais alta (cerca de 240 linhas em bin 1).")))
    if not isfin(B):                                  # never says that all is well without a measured solar edge
        if isfin(L) and ry <= 1.25 and m["sat"] <= 0.002:
            msgs.append(("info", tr("Linhas do espectro nítidas, mas o foco do TELESCÓPIO ainda não foi verificado.")))
    elif not [1 for lvl, _ in msgs + out if lvl in ("aviso", "erro")]:
        msgs.append(("ok", tr("Tudo próximo do melhor foco ✓")))
    return out + msgs, ind


def diagnose_order0(m, an):
    o = optics(an.cfg)
    if not m.get("ok"):
        return [("erro", tr(t)) for t in m["msgs"]], {}
    out, ind = [], {}
    if m["sat"] > 0.002:
        out.append(("erro", tr("Linha da fenda saturada (%.1f%% dos pixels): reduza exposição/ganho "
                            "ou use o filtro Hα / ND.") % (100 * m["sat"])))
    elif m["peak"] < 0.15 * m["maxval"]:
        out.append(("aviso", tr("Linha da fenda fraca (pico %.0f%% da escala): aumente exposição ou ganho.")
                    % (100 * m["peak"] / m["maxval"])))
    L, D = m["line_fwhm"], m["dust_fwhm"]
    ref = o["slit0_px"]
    if isfin(L):
        ind["Espessura"] = (L, ref, L / ref)
        if L > 1.6 * ref and len(an.history) < 6:
            out.append(("aviso", tr("Linha da fenda grossa (%.1f px; esperado ≈ %.1f px): "
                                 "gire o foco da câmera.") % (L, ref)))
    if isfin(L) and isfin(D) and L <= 1.3 * ref and D > 2.0 * max(2.5, an.best_seen("dust") if len(an.history) >= 6 else 2.5):
        out.append(("aviso", tr("Linha da fenda fina, mas entalhes borrados → ASTIGMATISMO: ajuste o "
                             "COLIMADOR.")))
    seg = [x for x in m["seg"] if isfin(x)]
    if len(seg) >= 5:
        ks = [k for k, x in enumerate(m["seg"]) if isfin(x)]
        sl, _ = linfit(ks, seg)
        mean = sum(seg) / len(seg)
        tilt = sl * (len(m["seg"]) - 1) / mean
        arch = (seg[len(seg) // 2] - 0.5 * (seg[0] + seg[-1])) / mean
        if abs(tilt) > 0.2 and max(seg) - min(seg) > 0.8:
            out.append(("aviso", tr("Espessura da linha cresce de um extremo ao outro → câmera INCLINADA.")))
        elif abs(arch) > 0.2 and max(seg) - min(seg) > 0.8:
            onde = tr("no centro") if arch > 0 else tr("nas pontas")
            out.append(("info", tr("Linha mais grossa %s → curvatura de campo da objetiva: escolha um "
                                "foco de compromisso (priorize o centro).") % onde))
    tL, vL = an.series("line")
    tD, vD = an.series("dust")
    pL, pD = vfit(tL, vL), vfit(tD, vD)
    ind["vL"], ind["vD"] = pL, pD
    if pL and pD:
        td = 0.5 * (math.sqrt(3) * pL[0] / pL[1] + math.sqrt(3) * pD[0] / pD[1])
        sep = abs(pL[2] - pD[2]) / (td + 1e-9)
        ind["sep"] = sep
        if sep > 0.5:
            out.append(("aviso", tr("Mínimos da espessura e dos entalhes em pontos diferentes "
                                 "(separação = %.1f× a profundidade de foco) → ajuste o COLIMADOR.") % sep))
        else:
            out.append(("ok", tr("Mínimos da espessura e dos entalhes coincidem → colimador OK.")))
    elif pL:
        out.append(("info", tr("Melhor foco da espessura no instante %.0f s do histórico.") % pL[2]))
    if not isfin(D):
        out.append(("info", tr("Nenhum entalhe de poeira detectado na linha da fenda "
                            "(fenda limpa ou sinal fraco).")))
    out.append(("info", tr("Ordem 0 é luz branca: faça o ajuste final na Hα (o foco muda um pouco com a cor).")))
    return out, ind

# ============================================================================
#  JANELA NO SHARPCAP (WinForms + GDI+)
# ============================================================================
import os
import time
import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
import System
from System import Action, Array
from System.Threading import Thread, ThreadStart
from System.Windows.Forms import (Form, Button, Label, TextBox, PictureBox, RichTextBox, BorderStyle,
                                  FormStartPosition, MessageBox, MessageBoxButtons, DialogResult, AnchorStyles, ScrollBars,
                                  ComboBox, ComboBoxStyle, CloseReason, CheckBox, FormWindowState)
from System.Drawing import (Bitmap, Graphics, Pen, SolidBrush, Color, Font, FontStyle, Point, Size,
                            PointF, RectangleF, StringFormat, StringAlignment, Icon)
from System.Drawing.Drawing2D import SmoothingMode, DashStyle

LANG_FILE = os.path.join(System.Environment.GetFolderPath(System.Environment.SpecialFolder.ApplicationData),
                         "pySolex_Foccus_lang.txt")


def load_language():
    try:
        with open(LANG_FILE) as fh:
            v = fh.read().strip()
    except Exception:
        try:
            v = str(System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName)
        except Exception:
            v = "en"
    _LANG[0] = v if v in [c for c, _n in LANGS] else "en"


load_language()

SET_FILE = os.path.join(System.Environment.GetFolderPath(System.Environment.SpecialFolder.ApplicationData),
                        "pySolex_Foccus_settings.txt")


def load_settings():
    """Values typed by the user in the last session (camera pixel and binning come from SharpCap)."""
    cfg = dict(DEFAULTS)
    try:
        with open(SET_FILE) as fh:
            for ln in fh.read().splitlines():
                k, sep, v = ln.partition("=")
                k = k.strip()
                if sep and k in DEFAULTS:
                    x = float(v)
                    if x >= 0 and isfin(x):
                        cfg[k] = int(x) if k in INT_KEYS else x
    except Exception:
        pass
    return cfg


def save_settings(cfg):
    try:
        with open(SET_FILE, "w") as fh:
            fh.write("\n".join("%s=%r" % (k, cfg[k]) for k in sorted(DEFAULTS)))
    except Exception:
        pass


class Stopped(Exception):
    """The user clicked Stop (or closed the window) during a capture or a sweep."""


TMP_FITS = os.path.join(System.IO.Path.GetTempPath(), "solex_foco_tmp.fits")

C_NOW = Color.FromArgb(21, 101, 192)
C_BEST = Color.FromArgb(46, 125, 50)
C_DUST = Color.FromArgb(239, 108, 0)
C_LIMB = Color.FromArgb(198, 40, 40)
C_GRID = Color.FromArgb(225, 225, 225)


HELP_PT = [k for k in TR if k.startswith("COMO USAR")][0]


def nice_ticks(lo, hi, n=5):
    if not (isfin(lo) and isfin(hi)) or hi <= lo:
        return []
    raw = (hi - lo) / float(n)
    mag = 10 ** math.floor(math.log10(raw))
    for f in (1, 2, 2.5, 5, 10):
        if f * mag >= raw:
            step = f * mag
            break
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(t)
        t += step
    return out


def fmt_tick(v):
    if abs(v) >= 100 or abs(v - round(v)) < 1e-6:
        return "%d" % int(round(v))
    return "%.1f" % v


def draw_plot(g, x, y, w, h, title, series, xlim=None, ylim=None, xlabel="", vlines=None, hlines=None,
              note=None):
    """series: lista de (xs, ys, cor, 'line'|'dot', rótulo)."""
    fnt = Font("Segoe UI", 8)
    fnt_t = Font("Segoe UI", 8.5, FontStyle.Bold)
    black = SolidBrush(Color.Black)
    gray = SolidBrush(Color.Gray)
    L, R, T, B = x + 48, x + w - 8, y + 20, y + h - 34
    g.DrawString(title, fnt_t, black, PointF(x + 48, y + 2))
    allx = [v for s in series for v in s[0] if isfin(v)]
    ally = [v for s in series for v, xx in zip(s[1], s[0]) if isfin(v) and isfin(xx)]
    if xlim is None:
        xlim = (min(allx), max(allx)) if allx else (0, 1)
    if ylim is None:
        ylim = (min(ally), max(ally)) if ally else (0, 1)
    x0, x1 = xlim
    y0, y1 = ylim
    if x1 <= x0:
        x1 = x0 + 1
    if y1 <= y0:
        y1 = y0 + 1
    pad = 0.06 * (y1 - y0)
    y0, y1 = y0 - pad, y1 + pad

    def X(v):
        return L + (v - x0) / (x1 - x0) * (R - L)

    def Y(v):
        return B - (v - y0) / (y1 - y0) * (B - T)
    gp = Pen(C_GRID)
    sf = StringFormat()
    sf.Alignment = StringAlignment.Center
    sfr = StringFormat()
    sfr.Alignment = StringAlignment.Far
    for tv in nice_ticks(x0, x1):
        g.DrawLine(gp, X(tv), T, X(tv), B)
        g.DrawString(fmt_tick(tv), fnt, gray, PointF(X(tv), B + 2), sf)
    for tv in nice_ticks(y0, y1, 4):
        g.DrawLine(gp, L, Y(tv), R, Y(tv))
        g.DrawString(fmt_tick(tv), fnt, gray, PointF(L - 3, Y(tv) - 7), sfr)
    g.DrawRectangle(Pen(Color.DarkGray), L, T, R - L, B - T)
    if xlabel:
        g.DrawString(xlabel, fnt, gray, PointF((L + R) / 2.0, B + 16), sf)
    g.SetClip(RectangleF(L, T, R - L, B - T))
    for (vx, col) in (vlines or []):
        if isfin(vx) and x0 <= vx <= x1:
            p = Pen(col, 1)
            p.DashStyle = DashStyle.Dot
            g.DrawLine(p, X(vx), T, X(vx), B)
    for (hy, col) in (hlines or []):
        if isfin(hy) and y0 <= hy <= y1:
            p = Pen(col, 1)
            p.DashStyle = DashStyle.Dash
            g.DrawLine(p, L, Y(hy), R, Y(hy))
    for xs, ys, col, mode, lab in series:
        if mode == "line":
            pen = Pen(col, 1.4)
            seg = []
            for a, b in zip(xs, ys):
                if isfin(a) and isfin(b) and x0 <= a <= x1:
                    seg.append(PointF(X(a), Y(min(max(b, y0 - (y1 - y0)), y1 + (y1 - y0)))))
                else:
                    if len(seg) > 1:
                        g.DrawLines(pen, Array[PointF](seg))
                    seg = []
            if len(seg) > 1:
                g.DrawLines(pen, Array[PointF](seg))
        else:
            br = SolidBrush(col)
            for a, b in zip(xs, ys):
                if isfin(a) and isfin(b) and y0 <= b <= y1:
                    g.FillEllipse(br, X(a) - 2.5, Y(b) - 2.5, 5, 5)
    g.ResetClip()
    # legenda
    ly = T + 4
    nlab = len([1 for q in series if q[4]])
    if nlab:                                              # white background: the legend may fall on the curves
        g.FillRectangle(SolidBrush(Color.White), R - 153, ly - 1, 150, 13 * nlab + 3)
    for xs, ys, col, mode, lab in series:
        if lab:
            g.FillRectangle(SolidBrush(col), R - 150, ly + 5, 10, 3)
            g.DrawString(lab, fnt, black, PointF(R - 136, ly - 1))
            ly += 13
    if note:
        g.DrawString(note, Font("Segoe UI", 9), gray, PointF(L + 10, (T + B) / 2.0 - 8))


# Ícone do programa (PNG embutido em base64: o script continua sendo um arquivo único)
ICON24_PNG = "iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAF4klEQVR4Xo2WXYheRxnHf3POnI/3az9NNrsJwULS3TZbYxB7I5oavFC0HwiiFSUXhbQXYrwSvMiNvZOARBBJQUEEiQVBk1AFZWureBEECc0m2Q0lbZN9N5vdN+/3ec/MOWdG5ry7toKCAwfmDOf5PWee+T/PM4Lx8ABz5uLF4PcXfnPCmGwKCvIsExTF7if/Y/g+Mggs+HgenefPfuufr738crbHFHuTyUPLL2RKvwo8KYTwrLUEcQU/CHDz/zaEEBRZRpaOyrm11gA3gyg8171/43eO7RwwtfCJZ4N67fKBpWMEcYw1xnrSZ2vtFr3tLXwp8bCw50gIDIIiz5nYN8fc4hOYvEB4nsjSlAe3V8kGvec6zdUr8uTp0/G1q387f+hTn7Zf//HFonnrhhQIEVQj3v7ZTxg132OmPoEaDjj+9NPlRq5fu0ZUa/CoPWL/kUU+e+Y7ZInCYll4Yjm/9L0z/rt//8v5k6dP/0nevvbuceDxIIrs5q1V+YtvP4+MKgQYZioeC7NVwsAQFpqlfbXSwU6s0ZEhnq3S/ccKv/zmn8nwyNWIl351WTqWYzq2NFpNC7d7Y3BRkGFMvRIyGxqiCI4GmlMNzdJ0l6mZXvnNl+c7rAmfNwchd2RAHEJLewxcCHdZjunYEhdZa3AxD2pVJAWzYUEtgi/WRrx4IGXffEhQiVBHY0xmOdgJWRoVfGa7y+utCn+kilNdmhQlw7HG542VSilkFJcH89ZPzzMTC6LAwRNe+biiulijerhBENQZzE9CnhEmdXrdmKmKx0sygS24aqulrWNs3bldMku207kXSLoPNxk177LwsRpHQs2Lc4r4aBWxr0LHNqjVKjB1ANXrUZubYbJW0LcFw9zyNTViTUtuVALee+sPaBkjgxCbF7gQlfH3fclUtU7gGU7VUvbPS8L9MZtpFVOfY6dnKZoFFU8yXZ/FF0Oq0xo1MEz3Mp7pp6ylPlMTdVpq90zBOcix1sezttT6pG9Zqhm8yYioEXFk+TAcfhwmGiTZYbzeNt69Kkbn+BVJWMkZVXwWo5xJ39DHIozACOEyZbwDl0BCWASWhjBMhk5OAuGJEkSnj9AKG+8jd+/GOAwu4XzpTlIwIce2As8tl2ra3cHYwXhl97FQOI7O8FUCwzZCC2gcRGQp6BE+Gb6wKOX0uMf70L6cCpB5Dp5vMWb89ApBR8HCsCDra/xqB4QPvsF6Xcg0NunT3lZs3BmQtnIOetDNKG1N4ThgxfgnyzPA+u4nKKxHJzfcHngsdTOGOwEy7COdhcgh6iJFTuf+Nu/fhYYHE3Wf4qFiPfXp5C4bPFwAx1Fxb7sjzzTtdg8X4pWBpLVToB5qepua9OGAfKeF6fdR7SGx0hyZC5nwBUUvp9MzvJkE6NyWDMfaGx5SUmSaif0HeOzzXyIZKtaVz6XtAPNAkTQV7fua7geKZEeTtHL6mxmtDU3/gUY80rzeDssdJENdMhzLMR3bk75EJwnzS8s8890f0BrlpMryRi/gtaakt6FgI2V0LyXdyVCtDNVM8bcVyXbGz7dD3hgEpY2zdQzHckzHdiITrjKZPCMbDsgM7KRjZV2xIWvK41TPsGgypg+5RgWP7uWs+4KVfsS6kqWSdpQobR3DscpqhxVSStkuj92J10I2SugB6dCVa8k71bCEhEnE5zpx6eDtjQhdDVHakCSKR6Mc7cr1KNmVpyhzRVrZlk+dPHH9r7++v66T5OjC8ifzV367Ip2zsBqxcuFH3F25ysz0JGrosbrZLR3cG3pEbiftPo+d+gpfPft9dOLqg8UxdJL41tj1p75w4nrZMsPGwrNRtX55/thxwmq1bJm+9GjeXKW3tYkfuJZZFq2xOISTIhRZzsTcPAtPHqPITdkyXew3V6+jksFzut+88u+mH9bnX8jS9IfAsTLfLQSV/7Ppj0Zl1mLLnL4ZxJVzerD5YdP/6LXl0qsXTlCYKbeYp6koXDruDX938pGbjKvCMo7Hlcf3Ot84d/Y/ri3/As++LNBa6YVuAAAAAElFTkSuQmCC"
ICON32_PNG = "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"


def _icon_bitmap(b64):
    from System import Convert
    from System.IO import MemoryStream
    return Bitmap(MemoryStream(Convert.FromBase64String(b64)))


class SolexFocoForm(Form):
    def __init__(self):
        try:
            self.Icon = Icon.FromHandle(_icon_bitmap(ICON32_PNG).GetHicon())
        except Exception:
            pass
        self.ClientSize = Size(1260, 820)
        self.StartPosition = FormStartPosition.CenterScreen
        try:                                            # cabe em telas pequenas (ex.: 1366×768)
            from System.Windows.Forms import Screen
            wa = Screen.PrimaryScreen.WorkingArea
            self.fit = (min(1260, wa.Width - 16), min(820, wa.Height - 40))
        except Exception:
            self.fit = None
        self.cfg = load_settings()
        self.an = Analyzer(self.cfg)
        self.running = False
        self.thread = None
        self.saved = {}
        self.last = None
        self.order0 = False
        self.af = None            # last telescope autofocus: dict(pos, wid, best, start)
        self.closing = False      # window closed while a frame was being captured
        self.build()
        if self.fit is not None:
            self.ClientSize = Size(self.fit[0], self.fit[1])
        self.read_camera_params()
        self.FormClosing += self.on_closing
        self.Resize += lambda s, e: self.redraw()
        self.redraw()

    # ------------------------------------------------------------------ interface
    def build(self):
        self.btn = Button(Text=tr("▶ Iniciar"), Location=Point(8, 8), Size=Size(95, 28))
        self.btn.Click += self.toggle
        self.Controls.Add(self.btn)
        self.regs = []            # (control, Portuguese text), for the language change
        b2 = Button(Text=tr("Zerar histórico"), Location=Point(108, 8), Size=Size(110, 28))
        b2.Click += self.clear_history
        self.Controls.Add(b2)
        self.regs.append((b2, "Zerar histórico"))
        b3 = Button(Text=tr("Re-escolher linhas"), Location=Point(223, 8), Size=Size(125, 28))
        b3.Click += self.reselect
        self.Controls.Add(b3)
        self.regs.append((b3, "Re-escolher linhas"))
        b4 = Button(Text=tr("Salvar PNG"), Location=Point(353, 8), Size=Size(85, 28))
        b4.Click += self.save_png
        self.Controls.Add(b4)
        self.regs.append((b4, "Salvar PNG"))
        self.btn_mode = Button(Text=tr("Modo: Hα"), Location=Point(443, 8), Size=Size(95, 28))
        self.btn_mode.Click += self.toggle_mode
        self.Controls.Add(self.btn_mode)
        self.boxes = {}
        self.params = []
        for lab, key, w in (("Pixel µm", "pixel_um", 40), ("Bin", "binning", 28), ("Fenda µm", "slit_um", 34),
                            ("Focal mm", "f_tel", 44), ("Seeing ″", "seeing_arcsec", 30),
                            ("Média", "avg_frames", 28), ("Interv. s", "interval_s", 32)):
            lb = Label(AutoSize=True)
            self.Controls.Add(lb)
            tb = TextBox(Text=str(self.cfg[key]), Width=w)
            self.Controls.Add(tb)
            self.boxes[key] = tb
            self.params.append((lb, tb, lab, w))
        # second row: spectroheliograph lenses and telescope autofocus
        self.params2 = []
        self.btn_af = Button(Location=Point(300, 40), Size=Size(190, 28))
        self.btn_af.Click += self.start_autofocus
        self.Controls.Add(self.btn_af)
        self.regs.append((self.btn_af, "▶ Autofoco do telescópio"))
        for lab, key, w in (("Colimador mm", "f_col", 44), ("Lente da câmera mm", "f_cam", 44), (None, None, 0),
                            ("Passo", "af_step", 44), ("Pontos", "af_points", 30),
                            ("Quadros/ponto", "af_frames", 28), ("Folga", "af_backlash", 44)):
            if key is None:
                self.params2.append((self.btn_af, None, None, 190))
                continue
            lb = Label(AutoSize=True)
            self.Controls.Add(lb)
            tb = TextBox(Text=str(self.cfg[key]), Width=w)
            self.Controls.Add(tb)
            self.boxes[key] = tb
            self.params2.append((lb, tb, lab, w))
        self.chk_open = CheckBox(AutoSize=False, Location=Point(916, 71), Size=Size(336, 21), Checked=bool(self.cfg["autoopen"]))
        self.chk_open.CheckedChanged += self.on_autoopen
        self.Controls.Add(self.chk_open)
        self.chk_open.Anchor = AnchorStyles.Top | AnchorStyles.Right
        self.regs.append((self.chk_open, "Abrir esta janela ao rodar o script"))
        self.cmb_lang = ComboBox(Location=Point(1150, 42), Width=102, DropDownStyle=ComboBoxStyle.DropDownList)
        for _c, name in LANGS:
            self.cmb_lang.Items.Add(name)
        self.cmb_lang.SelectedIndex = [c for c, _n in LANGS].index(_LANG[0])
        self.cmb_lang.Anchor = AnchorStyles.Top | AnchorStyles.Right
        self.cmb_lang.SelectedIndexChanged += self.on_language
        self.Controls.Add(self.cmb_lang)
        self.status = Label(Text=tr("Parado. Deixe o SharpCap em visualização ao vivo com o Sol parado na fenda."),
                            Location=Point(8, 73), Size=Size(900, 18), ForeColor=Color.DimGray)
        self.Controls.Add(self.status)
        self.pic = PictureBox(Location=Point(8, 94), Size=Size(900, 718), BorderStyle=BorderStyle.FixedSingle,
                              BackColor=Color.White)
        self.pic.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right
        self.Controls.Add(self.pic)
        self.diag = RichTextBox(Location=Point(916, 94), Size=Size(336, 220), ReadOnly=True,
                                BackColor=Color.FromArgb(250, 250, 250), Font=Font("Segoe UI", 10),
                                BorderStyle=BorderStyle.FixedSingle)
        self.diag.Anchor = AnchorStyles.Top | AnchorStyles.Right
        self.Controls.Add(self.diag)
        self.meas = TextBox(Location=Point(916, 320), Size=Size(336, 170), ReadOnly=True, Multiline=True,
                            Font=Font("Consolas", 9), ScrollBars=ScrollBars.Vertical)
        self.meas.Anchor = AnchorStyles.Top | AnchorStyles.Right
        self.Controls.Add(self.meas)
        self.hlp = TextBox(Location=Point(916, 496), Size=Size(336, 316), Font=Font("Segoe UI", 8.5), Multiline=True,
                           ReadOnly=True, ScrollBars=ScrollBars.Vertical, ForeColor=Color.FromArgb(55, 71, 79))
        self.hlp.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Right
        self.Controls.Add(self.hlp)
        self.apply_language()

    def apply_language(self):
        """Writes every text of the window in the current language."""
        self.Text = ("pySolex-Foccus  v" + VERSION + "  –  © 2026 " + AUTHOR +
                     tr("  (desenvolvido com auxílio de Claude, Anthropic)"))
        self.btn.Text = tr("■ Parar") if self.running else tr("▶ Iniciar")
        self.btn_mode.Text = tr("Modo: Ordem 0") if self.order0 else tr("Modo: Hα")
        for ctl, key in self.regs:
            ctl.Text = tr(key)
        x = 548
        for lb, tb, key, w in self.params:
            lb.Text = tr(key)
            lb.Location = Point(x, 14)
            x += lb.PreferredWidth + 2
            tb.Location = Point(x, 10)
            x += w + 10
        x = 8
        for lb, tb, key, w in self.params2:
            if tb is None:                              # the autofocus button
                lb.Location = Point(x + 6, 40)
                x += w + 18
                continue
            lb.Text = tr(key)
            lb.Location = Point(x, 46)
            x += lb.PreferredWidth + 2
            tb.Location = Point(x, 42)
            x += w + 10
        self.hlp.Text = tr(HELP_PT).replace("\n", "\r\n")

    def on_autoopen(self, s, e):
        self.cfg["autoopen"] = 1 if self.chk_open.Checked else 0
        save_settings(self.cfg)

    def clear_history(self, s, e):
        self.an.reset()
        if not self.running:
            self.af = None
        self.redraw()

    def on_language(self, s, e):
        _LANG[0] = LANGS[int(self.cmb_lang.SelectedIndex)][0]
        try:
            with open(LANG_FILE, "w") as fh:
                fh.write(_LANG[0])
        except Exception:
            pass
        self.apply_language()
        self.set_status(tr("Capturando…") if self.running else
                        tr("Parado. Deixe o SharpCap em visualização ao vivo com o Sol parado na fenda."))
        m = self.last
        if m is not None:
            try:                                        # last diagnosis again, in the new language
                msgs, ind = (diagnose_order0 if m.get("order0") else diagnose)(m, self.an)
                self.show(m, msgs, ind)
                return
            except Exception:
                pass
        self.redraw()

    def read_camera_params(self):
        try:
            cam = SharpCap.SelectedCamera
            if cam is None:
                return
            binv = 1
            try:
                bv = str(cam.Controls.Binning.Value)
                dd = ""
                for ch in bv:
                    if ch.isdigit():
                        dd += ch
                    elif dd:
                        break
                binv = int(dd) if dd else 1
            except Exception:
                pass
            try:
                # o SharpCap informa o pixel JÁ multiplicado pelo binning (QHY183M: 4,80 µm em 2x2)
                self.boxes["pixel_um"].Text = "%.2f" % (float(cam.PixelSize.Height) / binv)
            except Exception:
                pass
            try:
                bv = str(cam.Controls.Binning.Value)
                digits = ""
                for ch in bv:
                    if ch.isdigit():
                        digits += ch
                    elif digits:
                        break
                if digits:
                    self.boxes["binning"].Text = digits
            except Exception:
                pass
        except Exception:
            pass

    def apply_params(self):
        try:
            new = {}
            for key, tb in self.boxes.items():
                v = float(tb.Text.strip().replace(",", "."))
                if v < 0 or (v == 0 and key not in ("af_backlash", "interval_s", "seeing_arcsec")) or not isfin(v):
                    raise ValueError(key)
                new[key] = int(v) if key in INT_KEYS else v
            self.cfg.update(new)
            save_settings(self.cfg)
            return True
        except Exception:
            MessageBox.Show(tr("Valor numérico inválido nos parâmetros."), "pySolex-Foccus")
            return False

    def toggle_mode(self, s, e):
        self.order0 = not self.order0
        self.btn_mode.Text = tr("Modo: Ordem 0") if self.order0 else tr("Modo: Hα")
        self.an.ref_offsets = None
        self.an.reset()
        self.last = None
        self.set_status(tr("Modo ordem 0: rede como espelho, a fenda aparece como linha clara (use bin 1×1).")
                        if self.order0 else tr("Modo Hα: espectro com linhas escuras."))
        self.redraw()

    def set_status(self, s):
        self.status.Text = s

    def reselect(self, s, e):
        self.an.ref_offsets = None
        self.an.reset()
        self.redraw()

    def save_png(self, s, e):
        if self.pic.Image is None:
            return
        try:
            folder = SharpCap.CaptureFolder
        except Exception:
            folder = System.Environment.GetFolderPath(System.Environment.SpecialFolder.Desktop)
        p = os.path.join(folder, "foco_solex_%s.png" % time.strftime("%Y%m%d_%H%M%S"))
        self.pic.Image.Save(p)
        self.set_status(tr("Relatório salvo: ") + p)

    # ------------------------------------------------------------------ captura
    def prepare_capture(self):
        cam = SharpCap.SelectedCamera
        if cam is None:
            raise Exception(tr("Nenhuma câmera aberta no SharpCap."))
        ctl = cam.Controls.OutputFormat
        if "fmt" not in self.saved:                   # keeps the original if a restore failed before
            self.saved["fmt"] = ctl.Value
        fits = [v for v in ctl.AvailableValues if "fit" in str(v).lower()]
        if not fits:
            raise Exception(tr("O SharpCap não oferece saída FITS para esta câmera."))
        ctl.Value = fits[0]
        try:
            if "cs" not in self.saved:
                self.saved["cs"] = SharpCap.Settings.CreateCameraSettingsFile
            SharpCap.Settings.CreateCameraSettingsFile = False
        except Exception:
            pass

    def restore_capture(self):
        """Puts the SharpCap output format back. The original value is forgotten only after it was really restored."""
        ok = True
        if "fmt" in self.saved:
            ok = False
            for k in range(4):
                try:
                    ctl = SharpCap.SelectedCamera.Controls.OutputFormat
                    ctl.Value = self.saved["fmt"]
                    if str(ctl.Value) == str(self.saved["fmt"]):
                        ok = True
                        break
                except Exception:
                    if SharpCap.SelectedCamera is None:     # camera closed: nothing to restore
                        ok = True
                        break
                time.sleep(0.25)
            if ok:
                self.saved.pop("fmt")
        try:
            if "cs" in self.saved:
                SharpCap.Settings.CreateCameraSettingsFile = self.saved["cs"]
                self.saved.pop("cs")
        except Exception:
            pass
        return ok

    def check_stop(self):
        if not self.running:
            raise Stopped()

    def grab_one(self):
        self.check_stop()
        if os.path.exists(TMP_FITS):
            os.remove(TMP_FITS)
        SharpCap.SelectedCamera.CaptureSingleFrameTo(TMP_FITS)
        t0 = time.time()
        last = -1
        while True:                                   # espera o arquivo ficar completo
            if os.path.exists(TMP_FITS):
                sz = os.path.getsize(TMP_FITS)
                if sz > 2880 and sz == last:
                    break
                last = sz
            self.check_stop()
            if time.time() - t0 > 10:
                raise Exception(tr("O SharpCap não gravou o quadro (a visualização ao vivo está ativa?)"))
            time.sleep(0.05)
        rows, mv = read_fits(TMP_FITS, -160 if self.order0 else 220)
        return rows, mv                               # o último quadro fica no Temp (diagnóstico)

    def grab(self):
        n = max(1, int(self.cfg["avg_frames"]))
        acc, mv = self.grab_one()
        for k in range(n - 1):
            r2, _ = self.grab_one()
            acc = [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(acc, r2)]
        if n > 1:
            acc = [[v / n for v in r] for r in acc]
        return acc, mv

    def post(self, fn):
        """Runs fn in the window thread; ignored if the window no longer exists."""
        try:
            if self.IsHandleCreated and not self.IsDisposed:
                self.BeginInvoke(Action(fn))
                return True
        except Exception:
            pass
        except System.Exception:
            pass
        return False

    def worker(self):
        errors = 0
        note = None
        while self.running:
            t_start = time.time()
            try:
                rows, mv = self.grab()
                if self.order0:
                    m = self.an.measure_order0(rows, mv, time.time())
                    msgs, ind = diagnose_order0(m, self.an)
                else:
                    m = self.an.measure(rows, mv, time.time())
                    msgs, ind = diagnose(m, self.an)
                errors = 0
                self.post(lambda m=m, msgs=msgs, ind=ind: self.show(m, msgs, ind))
            except Stopped:
                break
            except Exception as ex:
                err = str(ex)
                errors += 1
                if errors >= 5:                          # does not insist forever (live view closed, etc.)
                    note = ("erro", tr("Erro: ") + err)
                    break
                self.post(lambda err=err: self.set_status(tr("Erro: ") + err))
                time.sleep(1.0)
            dt = float(self.cfg["interval_s"]) - (time.time() - t_start)
            while dt > 0 and self.running:               # short steps: Stop answers at once
                time.sleep(min(dt, 0.1))
                dt -= 0.1
        self.running = False
        if not self.post(lambda: self.stopped(note)):
            self.restore_capture()

    def begin(self, target, text):
        """Common start of the live measurement and of the autofocus."""
        try:
            self.prepare_capture()
        except Exception as ex:
            self.restore_capture()
            MessageBox.Show(str(ex), "pySolex-Foccus")
            return False
        self.running = True
        self.btn.Text = tr("■ Parar")
        self.btn_af.Enabled = False
        self.btn_mode.Enabled = False
        self.set_status(text)
        self.thread = Thread(ThreadStart(target))
        self.thread.IsBackground = True
        self.thread.Start()
        return True

    def toggle(self, s, e):
        if self.running:                                  # stops the measurement or the autofocus
            self.running = False
            self.btn.Enabled = False
            self.set_status(tr("Parando…"))
            return
        if self.thread is not None and self.thread.IsAlive:
            return
        if not self.apply_params():
            return
        self.af = None
        self.begin(self.worker, tr("Capturando…"))

    def stopped(self, note=None):
        restored = self.restore_capture()
        if self.closing:
            self.Close()
            return
        self.btn.Text = tr("▶ Iniciar")
        self.btn.Enabled = True
        self.btn_af.Enabled = True
        self.btn_mode.Enabled = True
        if note is not None:
            self.show_note(note)
        if restored:
            self.set_status(tr("Parado. Formato de saída do SharpCap restaurado."))
        else:
            self.set_status(tr("ATENÇÃO: o formato de saída do SharpCap ficou em FITS. Escolha de novo %s no SharpCap.")
                            % str(self.saved.get("fmt")))
        self.redraw()

    def on_closing(self, s, e):
        """The capture thread may be waiting for SharpCap's interface, so it must not be waited for here:
        the window is hidden and closes by itself when the current frame ends."""
        alive = self.thread is not None and self.thread.IsAlive
        self.running = False
        if alive and e.CloseReason == CloseReason.UserClosing and not self.closing:
            self.closing = True
            e.Cancel = True
            self.Hide()
            return
        self.restore_capture()

    # ------------------------------------------------------------------ autofoco do telescópio
    def get_focuser(self):
        f = None
        try:
            f = SharpCap.Focusers.SelectedFocuser
        except Exception:
            pass
        if f is None or not f.Connected:
            raise Exception(tr("Nenhum focalizador motorizado conectado no SharpCap."))
        return f

    def focuser_max(self, f):
        for name in ("MaxPosition", "MaxStep", "Maximum"):
            try:
                v = int(getattr(f, name))
                if v > 0:
                    return v
            except Exception:
                pass
        return None

    def start_autofocus(self, s, e):
        if self.running or (self.thread is not None and self.thread.IsAlive):
            return
        if not self.apply_params():
            return
        if self.order0:
            self.toggle_mode(None, None)                 # the solar edge exists only with the spectrum
        try:
            f = self.get_focuser()
            p0 = int(f.Position)
        except Exception as ex:
            MessageBox.Show(str(ex), "pySolex-Foccus")
            return
        n = max(9, min(41, self.cfg["af_points"])) // 2
        step, back = max(1, self.cfg["af_step"]), self.cfg["af_backlash"]
        lo, hi = p0 - n * step, p0 + n * step
        top = self.focuser_max(f)
        if lo - back < 0 or (top is not None and hi > top):
            MessageBox.Show(tr("A varredura iria de %d a %d, fora do curso do focalizador (0 a %s). O motor não foi movido. "
                               "Diminua o passo, os pontos ou a folga.") % (lo - back, hi, "?" if top is None else top),
                            "pySolex-Foccus")
            return
        q = tr("O motor vai se mover entre %d e %d (agora está em %d), em %d pontos.\n\nO Sol deve estar parado na fenda, "
               "com uma borda perto do meio do quadro e sem saturar. Confirme que esse curso está livre.\n\nComeçar?")
        if MessageBox.Show(q % (lo - back, hi, p0, 2 * n + 1), "pySolex-Foccus",
                           MessageBoxButtons.YesNo) != DialogResult.Yes:
            return
        self.af = dict(pos=[], wid=[], best=None, start=p0, range=(lo - 0.5 * step, hi + 0.5 * step))
        self.af_plan = (p0, step, n, back, top)
        self.begin(self.af_worker, tr("Autofoco: medindo antes de mover o motor…"))

    def move_focuser(self, target):
        """Absolute move, inside the range the user confirmed. Returns the position reported by the focuser."""
        self.check_stop()
        p0, step, n, back, top = self.af_plan
        target = int(round(target))
        if not (p0 - n * step - back <= target <= p0 + n * step):
            raise Exception("focuser target %d outside the confirmed range" % target)
        f = self.get_focuser()
        if int(f.Position) != target:
            f.Move(target)
            t0 = time.time()
            time.sleep(0.3)
            while f.IsMoving or (int(f.Position) != target and time.time() - t0 < 2.0):
                if not self.running:
                    for name in ("Stop", "Halt", "Abort"):    # if SharpCap offers it; otherwise the short move ends
                        try:
                            getattr(f, name)()
                            break
                        except Exception:
                            pass
                    raise Stopped()
                if time.time() - t0 > 180:
                    raise Exception(tr("O focalizador não terminou o movimento."))
                time.sleep(0.1)
        return int(f.Position)

    def af_measure(self):
        """Median limb width of several frames (the seeing changes the width from frame to frame)."""
        vals, sat = [], 0.0
        n = max(1, min(30, self.cfg["af_frames"]))
        for k in range(n):
            rows, mv = self.grab_one()
            w, st, _peak = quick_limb(rows, mv)
            sat = max(sat, st)
            if isfin(w):
                vals.append(w)
        if len(vals) < (n + 1) // 2:
            return NAN, sat
        return median(vals), sat

    def af_goto(self, target):
        """Final approach always upwards, like the sweep, so that the backlash is the same."""
        p0, step, n, back, top = self.af_plan
        low = max(p0 - n * step - back, int(round(target)) - max(back, step))
        self.move_focuser(low)
        got = self.move_focuser(target)
        time.sleep(0.7)
        return got

    def af_worker(self):
        p0, step, n, back, top = self.af_plan
        af = self.af
        moved = False
        note = None
        try:
            w0, sat = self.af_measure()
            if sat > 0.01:
                raise Exception(tr("Imagem saturada: reduza a exposição ou o ganho. O motor não foi movido."))
            if not isfin(w0):
                raise Exception(tr("Não há borda do Sol perto do meio do quadro. O motor não foi movido."))
            moved = True
            self.move_focuser(p0 - n * step - back)
            for k in range(-n, n + 1):
                self.post(lambda k=k: self.set_status(tr("Autofoco: ponto %d de %d…") % (k + n + 1, 2 * n + 1)))
                got = self.move_focuser(p0 + k * step)
                time.sleep(0.7)
                w, _sat = self.af_measure()
                af["pos"].append(got)
                af["wid"].append(w)
                self.post(self.redraw)
            kind, best = autofocus_result(af["pos"], af["wid"])
            if kind in ("ok", "edge"):
                af["best"] = best
                got = self.af_goto(best)
                w1, _sat = self.af_measure()
                if kind == "edge":
                    note = ("aviso", tr("O melhor ponto está no fim da varredura (posição %d). O focalizador ficou lá: "
                                      "clique de novo no autofoco para continuar.") % got)
                elif isfin(w1) and w1 <= 1.15 * w0:
                    note = ("ok", tr("Telescópio focado na posição %d: limbo de %.1f px (%.1f″). Antes: %.1f px na posição %d.")
                            % (got, w1, w1 * optics(self.cfg)["scale"], w0, p0))
                else:
                    got = self.af_goto(p0)
                    note = ("aviso", tr("O resultado não ficou melhor que o inicial (turbulência?). O focalizador voltou à "
                                      "posição %d. Tente com mais quadros por ponto.") % got)
            else:
                got = self.af_goto(p0)
                txt = (tr("A largura do limbo quase não mudou: aumente o passo. O focalizador voltou à posição %d.")
                       if kind == "flat" else
                       tr("A borda do Sol sumiu em muitos pontos: diminua o passo ou recentre o Sol. "
                          "O focalizador voltou à posição %d."))
                note = ("aviso", txt % got)
        except Stopped:
            try:
                cur = int(self.get_focuser().Position)
            except Exception:
                cur = -1
            note = ("aviso", tr("Autofoco interrompido na posição %d. A posição inicial era %d.") % (cur, p0))
        except Exception as ex:
            note = ("erro", str(ex) + (("\r\n" + tr("A posição inicial era %d.") % p0) if moved else ""))
        self.running = False
        if not self.post(lambda: self.stopped(note)):
            self.restore_capture()

    # ------------------------------------------------------------------ exibição
    def show_note(self, note):
        """One message in the diagnosis box (end of the autofocus, repeated error)."""
        lvl, txt = note
        self.diag.Clear()
        self.diag.SelectionColor = {"erro": Color.FromArgb(183, 28, 28), "aviso": Color.FromArgb(230, 81, 0),
                                    "ok": Color.FromArgb(27, 94, 32)}[lvl]
        self.diag.SelectionFont = Font("Segoe UI", 10, FontStyle.Bold)
        self.diag.AppendText({"erro": "✖ ", "aviso": "▲ ", "ok": "✔ "}[lvl] + txt + "\r\n")

    def show(self, m, msgs, ind):
        self.last = m
        self.diag.Clear()
        cols = {"erro": Color.FromArgb(183, 28, 28), "aviso": Color.FromArgb(230, 81, 0),
                "ok": Color.FromArgb(27, 94, 32), "info": Color.FromArgb(55, 71, 79)}
        sym = {"erro": "✖ ", "aviso": "▲ ", "ok": "✔ ", "info": "• "}
        for lvl, txt in msgs:
            self.diag.SelectionColor = cols[lvl]
            self.diag.SelectionFont = Font("Segoe UI", 10, FontStyle.Bold if lvl != "info" else FontStyle.Regular)
            self.diag.AppendText(sym[lvl] + txt + "\r\n\r\n")
        o = optics(self.cfg)
        f2 = lambda v, fm="%.2f": (fm % v) if isfin(v) else "—"
        lines = []
        if m.get("ok") and m.get("order0"):
            lines = [
                tr("MODO ORDEM 0 (imagem da fenda)"),
                tr("Pico: %.0f / %.0f (%.0f%%)  sat %.2f%%") % (m["peak"], m["maxval"], 100 * m["peak"] / m["maxval"], 100 * m["sat"]),
                tr("Espessura da linha: %s px") % f2(m["line_fwhm"]),
                tr("  esperado (fenda %.0f µm): %.2f px") % (self.cfg["slit_um"], o["slit0_px"]),
                tr("  melhor visto: %s px") % f2(self.an.best_seen("line")),
                tr("Entalhes de poeira: %s px (%d)") % (f2(m["dust_fwhm"]), len(m["dust"])),
                tr("Ao longo da fenda: ") + " ".join(f2(v, "%.1f") for v in m["seg"]),
            ]
            if "sep" in ind:
                lines.append(tr("Separação dos mínimos: %.2f × prof. foco") % ind["sep"])
            self.set_status(tr("Ordem 0 – último quadro: %s   (%d × %d px)") % (time.strftime("%H:%M:%S"), m["nx"], m["ny"]))
        elif m.get("ok"):
            lines = [
                tr("Pico: %.0f / %.0f (%.0f%%)  sat %.2f%%") % (m["peak"], m["maxval"], 100 * m["peak"] / m["maxval"], 100 * m["sat"]),
                tr("Linhas finas: %s px (%d)  = %s Å") % (f2(m["line_fwhm"]), len(m["lines"]),
                                                     f2(m["line_fwhm"] * o["disp"] if isfin(m["line_fwhm"]) else NAN, "%.3f")),
                tr("  limite teórico: %.2f px") % o["line_floor"],
                tr("  melhor visto:   %s px") % f2(self.an.best_seen("line")),
                tr("Poeira: %s px (%d riscos)") % (f2(m["dust_fwhm"]), len(m["dust"])),
                tr("Limbo: %s px = %s″") % (f2(m["limb_fwhm"]), f2(m["limb_fwhm"] * o["scale"] if isfin(m["limb_fwhm"]) else NAN, "%.1f")),
                tr("Núcleo Hα: profundidade %.2f") % m["core_depth"],
                tr("Ao longo da fenda: ") + " ".join(f2(v, "%.1f") for v in m["seg"]),
            ]
            if "sep" in ind:
                lines.append(tr("Separação dos mínimos: %.2f × prof. foco") % ind["sep"])
            lines.append(tr("Escala: %.3f Å/px · %.2f ″/px") % (o["disp"], o["scale"]))
            self.set_status(tr("Último quadro: %s   (%d × %d px)") % (time.strftime("%H:%M:%S"), m["nx"], m["ny"]))
        self.meas.Text = "\r\n".join(lines)
        self.redraw()

    def redraw(self):
        W, H = max(300, self.pic.Width - 2), max(300, self.pic.Height - 2)
        bmp = Bitmap(W, H)
        g = Graphics.FromImage(bmp)
        g.SmoothingMode = SmoothingMode.AntiAlias
        g.Clear(Color.White)
        m = self.last
        o = optics(self.cfg)
        an = self.an
        h1 = int(H * 0.30)
        h3 = H - 2 * h1
        w2 = W // 2
        if m is None or not m.get("ok"):
            txt = tr("Aguardando quadros…  Clique em ▶ Iniciar.") if m is None else "\n".join(tr(s) for s in m["msgs"])
            g.DrawString(txt, Font("Segoe UI", 12), SolidBrush(Color.Gray), PointF(30, 30))
        else:
            o0 = bool(m.get("order0"))
            if o0:
                # perfil através da linha da fenda (ordem 0), ±25 px em torno do centro
                c0 = int(round(m["yH"]))
                a0, b0 = max(0, c0 - 25), min(m["ny"], c0 + 26)
                dy = [k - m["yH"] for k in range(a0, b0)]
                ser = []
                if an.best is not None:
                    ser.append((dy, an.best["rel"][a0:b0], C_BEST, "line", tr("melhor visto")))
                ser.append((dy, m["rel"][a0:b0], C_NOW, "line", tr("atual")))
                draw_plot(g, 0, 0, w2, h1, tr("Linha da fenda (ordem 0) – espessura %s px (esperado %.1f)") %
                          (("%.2f" % m["line_fwhm"]) if isfin(m["line_fwhm"]) else "—", o["slit0_px"]),
                          ser, xlabel=tr("pixel através da linha da fenda"))
            else:
                # perfil espectral
                dy = [(k - m["yH"]) * o["disp"] for k in range(m["ny"])]
                ser = []
                if an.best is not None:
                    ser.append((dy, an.best["rel"], C_BEST, "line", tr("melhor visto")))
                ser.append((dy, m["rel"], C_NOW, "line", tr("atual")))
                draw_plot(g, 0, 0, w2, h1, tr("Perfil espectral – linhas finas %s px (limite %.1f)") %
                          (("%.2f" % m["line_fwhm"]) if isfin(m["line_fwhm"]) else "—", o["line_floor"]),
                          ser, xlabel=tr("Δλ em relação ao núcleo (Å)"),
                          vlines=[((r["pos"] - m["yH"]) * o["disp"], Color.Gray) for r in m["lines"]])
            # poeira
            x0, x1 = m["band"]
            S = m["spatial"]
            norm = median(S[x0:x1]) or 1.0
            Sn = [v / norm for v in S]
            if m["dust"]:
                d0 = max(m["dust"], key=lambda d: d["depth"])
                c = int(d0["pos"])
                a, b = max(0, c - 40), min(len(S), c + 41)
                xs = list(range(a, b))
                ser = []
                if an.best is not None:
                    ser.append((xs, an.best["spatial"][a:b], C_BEST, "line", tr("melhor visto")))
                ser.append((xs, Sn[a:b], C_DUST, "line", tr("atual")))
                draw_plot(g, 0, h1, w2, h1, tr("Risco de poeira na fenda – FWHM %.2f px (%d riscos)") %
                          (m["dust_fwhm"], len(m["dust"])), ser, xlabel=tr("pixel ao longo da fenda"))
            else:
                draw_plot(g, 0, h1, w2, h1, tr("Perfil ao longo da fenda – nenhum risco de poeira"),
                          [(list(range(len(Sn))), Sn, C_DUST, "line", "")], xlabel=tr("pixel ao longo da fenda"))
            # limbo
            if m["limbs"]:
                L0 = m["limbs"][0]
                def edge(sp, x):                       # aligned by the edge: the Sun may drift
                    a, b = max(0, x - 50), min(len(sp), x + 51)
                    return [q - x for q in range(a, b)], sp[a:b]
                ser = []
                bl = an.best_limb
                if bl is not None and len(bl["spatial"]) == len(Sn):
                    ser.append(edge(bl["spatial"], bl["x"]) + (C_BEST, "line", tr("melhor visto")))
                ser.append(edge(Sn, L0["x"]) + (C_LIMB, "line", tr("atual")))
                draw_plot(g, w2, h1, W - w2, h1, tr("Borda do limbo – %.2f px (turbulência ≈ %.1f px)") %
                          (m["limb_fwhm"], o["seeing_px"]), ser, xlabel=tr("pixels a partir da borda"))
            else:
                draw_plot(g, w2, h1, W - w2, h1, tr("Borda do limbo"), [], xlabel=tr("pixel ao longo da fenda"),
                          note=(tr("Ordem 0: o limbo não se aplica") if o0 else
                                tr("Limbo não está no meio da fenda (mova o Sol em DEC até a borda cruzar o centro)")))
            # quadro: perfil das colunas (posição do Sol na fenda)
            draw_plot(g, w2, 0, W - w2, h1, tr("Sinal ao longo da fenda (%d px)") % m["nx"],
                      [(list(range(len(S))), S, Color.DimGray, "line", "")], xlabel=tr("pixel ao longo da fenda"),
                      vlines=[(d["pos"], C_DUST) for d in m["dust"]] + [(L["x"], C_LIMB) for L in m["limbs"]],
                      hlines=[(m["maxval"], Color.Red)])
        if self.af is not None and self.af["pos"]:
            self.draw_autofocus(g, 0, 2 * h1, W, h3)
        else:
            self.draw_history(g, W, h1, h3, o)
        g.Dispose()
        old = self.pic.Image
        self.pic.Image = bmp
        if old is not None:
            old.Dispose()


    def draw_history(self, g, W, h1, h3, o):
        """Widths against time (V-curves made by turning a focus by hand)."""
        an = self.an
        ser = []
        vls = []
        allv = []
        o0m = self.order0
        for key, col, lab in (("line", C_NOW, tr("espessura da linha (espectral)") if o0m else tr("linhas finas (espectral)")),
                              ("dust", C_DUST, tr("entalhes (fenda)") if o0m else tr("poeira (fenda)")),
                              ("limb", C_LIMB, tr("limbo (telescópio)"))):
            t, v = an.series(key)
            if [1 for q in v if isfin(q)]:
                ser.append((t, v, col, "dot", lab))
                allv += [q for q in v if isfin(q)]
                p = vfit(t, v)
                if p:
                    tt = [min(t) + (max(t) - min(t)) * k / 200.0 for k in range(201)]
                    ser.append((tt, [math.sqrt(p[0] ** 2 + (p[1] * (q - p[2])) ** 2) for q in tt], col, "line", ""))
                    vls.append((p[2], col))
        ylim = (0, min(percentile(allv, 98) * 1.2 + 1, 60)) if allv else (0, 10)
        draw_plot(g, 0, 2 * h1, W, h3, tr("Histórico / curvas em V – gire UM ajuste devagar, passando pelo ponto de foco"),
                  ser, ylim=ylim, xlabel=tr("tempo desde 'Zerar' (s)"), vlines=vls,
                  hlines=[(o["slit0_px"] if self.order0 else o["line_floor"], C_NOW)],
                  note=None if ser else tr("Sem medidas ainda"))

    def draw_autofocus(self, g, x, y, w, h):
        af = self.af
        ps = [float(p) for p in af["pos"]]
        ser = [(ps, af["wid"], C_LIMB, "dot", tr("limbo (telescópio)"))]
        ok = [(p, v) for p, v in zip(ps, af["wid"]) if isfin(v)]
        if len(ok) > 1:
            ser.append(([p for p, _v in ok], [v for _p, v in ok], C_LIMB, "line", ""))
        vl = [(float(af["start"]), Color.Gray)]
        if af.get("best") is not None:
            vl.append((float(af["best"]), C_BEST))
        top = max([v for _p, v in ok]) * 1.15 if ok else 10
        draw_plot(g, x, y, w, h, tr("Autofoco do telescópio – largura do limbo (px)"), ser, xlim=af["range"],
                  ylim=(0, top), xlabel=tr("posição do focalizador (passos)"), vlines=vl)


APP_KEY = "pySolex-Foccus window"      # one window for the whole SharpCap session, even if the script is run again


def launch_solex_foco():
    dom = System.AppDomain.CurrentDomain
    f = dom.GetData(APP_KEY)
    try:
        if f is not None and not f.IsDisposed:
            f.closing = False                             # it was closing after the last frame: stays open
            f.Show()
            if f.WindowState == FormWindowState.Minimized:
                f.WindowState = FormWindowState.Normal
            f.Activate()
            return
    except Exception:
        pass
    f = SolexFocoForm()
    dom.SetData(APP_KEY, f)
    f.Show()


def open_when_ready():
    """Opens the window in SharpCap's interface thread, after the script has finished loading."""
    try:
        clr.AddReference("PresentationFramework")
        clr.AddReference("WindowsBase")
        from System.Windows import Application
        Application.Current.Dispatcher.BeginInvoke(Action(launch_solex_foco))
    except Exception:
        try:
            SharpCap.MainWindow.RunInUIThread(launch_solex_foco)
        except Exception:
            pass                                          # the toolbar button always works


try:
    _btn_icon = _icon_bitmap(ICON24_PNG)
except Exception:
    _btn_icon = None
SharpCap.AddCustomButton("pySolex-Foccus", _btn_icon, tr("pySolex-Foccus: foco e alinhamento do Sol'Ex"), launch_solex_foco)
if load_settings()["autoopen"]:
    open_when_ready()
