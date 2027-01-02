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
| Largeur des raies spectrales (axe spectral) | mise au point de l'objectif de la caméra |
| Largeur des traces de poussière de la fente (axe de la fente) | mise au point du collimateur et astigmatisme |
| Largeur du limbe solaire (limbe au milieu de la fente) | mise au point du télescope |
| Épaisseur de l'image de la fente à l'ordre 0 | mise au point de la caméra sans la dispersion du réseau |

Les résultats sont affichés sous forme de graphiques et de **courbes en V** (largeur × temps) : le minimum de chaque
courbe est la meilleure mise au point. Un diagnostic en texte indique quoi régler.

## Configuration requise
- SharpCap 4.x **Pro** (scripts)
- Caméra monochrome compatible avec SharpCap (testé avec une QHY183M)

## Installation
> **⬇ Télécharger :** ouvrez [pySolex_Foccus.py](https://github.com/luishca-lab/pySolex-Foccus/blob/main/pySolex_Foccus.py) et cliquez sur l'icône **Download raw file** (flèche vers le bas, en haut à droite).

1. Téléchargez `pySolex_Foccus.py` (lien ci-dessus). L'icône est intégrée.
2. Dans SharpCap : menu **Scripting → Run Script…** et choisissez le fichier. **La fenêtre s'ouvre toute seule.**
3. Un bouton **pySolex-Foccus** est aussi ajouté à la barre d'outils de SharpCap, pour rouvrir la fenêtre. S'il n'est pas
   visible, cherchez derrière la petite flèche au bout de la barre.
   Pour charger le script à chaque fois : paramètres de SharpCap, **Startup Scripts** (décochez *Ouvrir cette fenêtre au
   lancement du script* si vous ne voulez que le bouton).

## Utilisation rapide
> Ne regardez jamais le Soleil à travers le télescope ou une lunette guide sans filtre.

**Avant de commencer**
- **ROI :** plus haute que pour l'imagerie (environ 240 lignes en bin 1), pour inclure des raies fines.
- **Pose :** plus courte que pour l'imagerie. Le continu ne doit pas saturer.
- **Focales :** saisissez celles de votre collimateur, de l'objectif caméra et du télescope. Elles sont mémorisées.

1. Soleil immobile sur la fente, raie Hα au centre de la ROI. Cliquez sur **▶ Démarrer**.
2. Cliquez sur **Remettre à zéro** et tournez lentement la **mise au point de la caméra** en passant par le meilleur point :
   le minimum de la courbe bleue est le foyer.
3. Si les minimums des raies (bleu) et des poussières (orange) ne coïncident pas, réglez le **collimateur** et recommencez.
   Sans poussière visible sur la fente, le script ne peut pas vérifier le collimateur.
4. Mise au point du **télescope** : déplacez le Soleil le long de la fente jusqu'à ce qu'un bord soit près du milieu de
   l'image, puis
   - **à la main :** cliquez sur **Remettre à zéro**, tournez la mise au point et cherchez le minimum de la courbe rouge ; ou
   - **avec un moteur :** utilisez l'autofocus (ci-dessous).
5. Le **mode Ordre 0** (réseau en miroir) mesure l'épaisseur de l'image de la fente.
6. Cliquez sur **■ Arrêter** et fermez la fenêtre avant de lancer un script de balayage, comme
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Autofocus du télescope
Il faut un focuser motorisé connecté à SharpCap, déjà proche du foyer.

<img src="window_autofocus.png" width="700" alt="Autofocus du télescope">

1. Cliquez sur **■ Arrêter** et vérifiez *Pas*, *Points*, *Images/point* et *Jeu* (en pas du focuser).
2. Cliquez sur **▶ Autofocus du télescope**. Le script affiche la course du moteur et **demande confirmation**.
3. Il mesure le limbe à chaque point, toujours dans le même sens, et s'arrête au plus net.

- **■ Arrêter** l'interrompt. Le moteur ne sort jamais de la course confirmée.
- Si le résultat n'est pas meilleur qu'au départ, le focuser revient à la position initiale.
- *Pas* : si la courbe est plate, augmentez-le ; si le bord disparaît aux extrémités, réduisez-le. Le *Jeu* doit dépasser le
  jeu réel de votre focuser (important pour une mise au point par miroir).
- Avec une forte turbulence, utilisez plus d'images par point.

> **Nouvelle fonction, testée seulement en simulation pour l'instant.** La première fois, restez près du télescope et
> commencez par une petite course.

## Paramètres par défaut
Modifiables dans la fenêtre et mémorisés : pixel, binning, fente 7 µm, collimateur 80 mm, objectif caméra 125 mm, focale du
télescope 500 mm, seeing 3″ et valeurs de l'autofocus. Fixes au début du script (`DEFAULTS`) : réseau 2400 traits/mm et angle
de diffraction 38° (Sol'Ex).

## Nouveautés
**v1.8.0**
- **Autofocus du télescope** avec un focuser motorisé connecté à SharpCap.
- La fenêtre s'ouvre toute seule au lancement du script, et une seule peut être ouverte.
- *Arrêter* : le format de sortie d'origine de SharpCap est vérifié après son rétablissement, avec un avertissement en cas d'échec.
- Nouveaux champs pour les focales du collimateur et de l'objectif caméra ; les valeurs sont mémorisées.
- Indications plus claires sur la hauteur de la ROI, la pose et le bord du Soleil.
- Le graphique du limbe se compare maintenant au meilleur limbe observé.
- Corrigé : la fenêtre indiquait que tout était proche du meilleur foyer même sans bord du Soleil pour vérifier le télescope.
- Merci à **K. M. Harrison** pour les tests de la v1.7.1 et ses suggestions.

## Auteurs
© 2026 **Prof. Dr. Luis Humberto C. Andrade** et **Sandro Marcio Lima** — Groupe de spectroscopie optique et photothermique
(GEOF), Université d'État du Mato Grosso do Sul (UEMS), Dourados-MS, Brésil.

Développé avec l'aide de l'intelligence artificielle **Claude (Anthropic)**. Licence MIT (voir `LICENSE`).
Historique des versions et citation : voir le [README en anglais](README.md).
