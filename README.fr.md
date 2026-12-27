# pySolex-Foccus
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25307562.svg)](https://doi.org/10.5281/zenodo.25307562)

[English](README.md) · **Français** · [Italiano](README.it.md) · [Português](README.pt-BR.md)

<img src="pySolex_Foccus.png" width="128" alt="pySolex-Foccus icon">

Assistant de **mise au point et d'alignement** pour le spectrohéliographe **Sol'Ex**, sous forme de script pour **SharpCap**
(IronPython). La fenêtre existe en **anglais, français, italien et portugais** (choix de la langue dans la fenêtre).

<img src="window_fr.png" width="850" alt="Fenêtre de pySolex-Foccus">

*Fenêtre dessinée à partir de données simulées.*

Le script capture des images de la vue directe et les mesure pendant que vous tournez la mise au point :

| Mesure | Ce qu'elle indique |
|---|---|
| Largeur des raies spectrales (axe spectral) | mise au point de l'objectif de la caméra (125 mm) |
| Largeur des traces de poussière de la fente (axe de la fente) | mise au point du collimateur (80 mm) et astigmatisme |
| Largeur du limbe solaire (limbe au milieu de la fente) | mise au point du télescope |
| Épaisseur de l'image de la fente à l'ordre 0 | mise au point de la caméra sans la dispersion du réseau |

Les résultats sont affichés sous forme de graphiques et de **courbes en V** (largeur × temps) : le minimum de chaque
courbe est la meilleure mise au point. Un diagnostic en texte indique quoi régler.

## Configuration requise
- SharpCap 4.x **Pro** (scripts)
- Caméra monochrome compatible avec SharpCap (testé avec une QHY183M)

## Installation
1. Téléchargez `pySolex_Foccus.py` (cliquez sur le fichier, puis sur *Download raw file*). L'icône est intégrée.
2. Dans SharpCap : **Scripting → Run Script…** et choisissez le fichier.
3. Cliquez sur le bouton **pySolex-Foccus** dans la barre d'outils de SharpCap.
   Pour le charger à chaque fois : **File → SharpCap Settings → Startup Scripts**.

## Utilisation rapide
> Ne regardez jamais le Soleil dans le télescope ou dans une lunette guide sans filtre.

1. Soleil immobile sur la fente, raie Hα au centre de la ROI, sans saturation. Cliquez sur **▶ Démarrer**.
2. Cliquez sur **Remettre à zéro** et tournez lentement la **mise au point de la caméra** en passant par le meilleur
   point : le minimum de la courbe bleue est la mise au point.
3. Si les minimums des raies (bleu) et des poussières (orange) ne coïncident pas, réglez le **collimateur** et recommencez.
4. Amenez le limbe au milieu de la fente, cliquez sur **Remettre à zéro** et tournez la **mise au point du télescope** :
   le minimum de la courbe rouge est la mise au point.
5. Le **mode ordre 0** (réseau en miroir) mesure l'épaisseur de l'image de la fente.
6. Cliquez sur **■ Arrêter** et fermez la fenêtre avant de lancer un script de balayage, comme
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Paramètres par défaut
Modifiables dans la fenêtre : pixel 2,4 µm, binning 2, fente 7 µm, focale du télescope 500 mm, seeing 3″.
Fixés au début du script (`DEFAULTS`) : collimateur 80 mm, objectif de la caméra 125 mm, réseau 2400 traits/mm.

## Auteurs
© 2026 **Prof. Dr. Luis Humberto C. Andrade** et **Sandro Marcio Lima** — Groupe de spectroscopie optique et photothermique
(GEOF), Université d'État du Mato Grosso do Sul (UEMS), Dourados-MS, Brésil.

Développé avec l'aide de l'intelligence artificielle **Claude (Anthropic)**. Licence MIT (voir `LICENSE`).
Historique des versions et citation : voir le [README en anglais](README.md).
