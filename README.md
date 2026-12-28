> **⚠ Known issues in v1.7.1: a new version is being prepared**
>
> Thanks to the first users who tested the script. These problems are being fixed in v1.8.0:
>
> - **The window does not open by itself.** After running the script, click the **pySolex-Foccus** button on the SharpCap toolbar. If you do not see it, look behind the small arrow at the right end of the toolbar.
> - **Stop:** one user reported that SharpCap seemed to keep saving FITS files after *Stop*. After stopping, please check the output format in SharpCap and select your usual one again if needed. Click the toolbar button only once, because each click opens another window.
> - **Limb edge plot:** the green "best seen" curve is wrong. It should show the sharpest solar edge measured so far, but it shows the edge from another frame, so it can look worse than the current one. Please use only the red curve and the number in the title.
> - **Focal lengths:** the script assumes an 80 mm collimator and a 125 mm camera lens. For other instruments, change `f_col` and `f_cam` near the top of the file. Otherwise the values in arcseconds and ångströms are wrong; the widths in pixels are correct.
> - **Collimator:** if there is no visible dust on the slit, the script cannot check the collimator. Ignore the advice to evaluate it with the limb.
>
> **Tip:** use a taller ROI than for imaging (about 240 rows at bin 1) and a shorter exposure, so that nothing is saturated.
>
> Found something else? Please open an **Issue** on this page.
# pySolex-Foccus
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25307562.svg)](https://doi.org/10.5281/zenodo.25307562)

**English** · [Français](README.fr.md) · [Italiano](README.it.md) · [Português](README.pt-BR.md)

<img src="pySolex_Foccus.png" width="128" alt="pySolex-Foccus icon">

**Focus and alignment** assistant for the **Sol'Ex** spectroheliograph, as a script for **SharpCap** (IronPython).
The window is available in **English, French, Italian and Portuguese** (language selector in the window).

<img src="window_en.png" width="850" alt="pySolex-Foccus window">

*Window drawn from simulated data.*

The script captures frames from the live view and measures them while you turn the focus:

| Measurement | What it tells you |
|---|---|
| Width of the spectral lines (spectral axis) | focus of the camera lens (125 mm) |
| Width of the dust lines on the slit (slit axis) | focus of the collimator (80 mm) and astigmatism |
| Width of the solar limb (limb in the middle of the slit) | telescope focus |
| Thickness of the slit image in order 0 | camera lens focus without the dispersion of the grating |

The results are shown as plots and **V-curves** (width × time while the focus is being turned): the minimum of each
curve is the best focus. A text diagnosis tells you what to adjust.

## Requirements
- SharpCap 4.x **Pro** (scripting)
- Monochrome camera supported by SharpCap (tested with a QHY183M)

## Installation
1. Download `pySolex_Foccus.py` (click the file, then the *Download raw file* button). The icon is embedded.
2. In SharpCap: **Scripting → Run Script…** and select the file.
3. Click the **pySolex-Foccus** button in the SharpCap toolbar.
   To load it every time: **File → SharpCap Settings → Startup Scripts**.

## Quick start
> Never look at the Sun through the telescope or an unfiltered guide scope.

1. Sun stationary on the slit, Hα line in the center of the ROI, not saturated. Click **▶ Start**.
2. Click **Reset history** and slowly turn the **camera lens focus**, passing through the best point: the minimum of the
   blue curve is the focus.
3. If the minima of the lines (blue) and of the dust (orange) do not coincide, adjust the **collimator** and repeat.
4. Bring the limb to the middle of the slit, click **Reset history** and turn the **telescope focus**: the minimum of
   the red curve is the focus.
5. **Order 0 mode** (grating as a mirror) measures the thickness of the slit image.
6. Click **■ Stop** and close the window before running a scanning script, such as
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Default parameters
Editable in the window: pixel 2.4 µm, binning 2, slit 7 µm, telescope focal length 500 mm, seeing 3″.
Fixed at the top of the script (`DEFAULTS`): collimator 80 mm, camera lens 125 mm, grating 2400 lines/mm.

## Changelog
**v1.7.1**
- Window in English, French, Italian and Portuguese.
- Fixed an error shown by SharpCap when the window was closed during a measurement.
- *Stop* responds faster; the instructions in the window can be scrolled on small screens.
- README in English, French and Italian; the script can now be downloaded directly.

**v1.6.2** – first public version (Portuguese only).

## Authors
© 2026 **Prof. Dr. Luis Humberto C. Andrade** and **Sandro Marcio Lima** — Optical and Photothermal Spectroscopy Group
(GEOF), State University of Mato Grosso do Sul (UEMS), Dourados-MS, Brazil.

Developed with the assistance of the artificial intelligence **Claude (Anthropic)**. MIT License (see `LICENSE`).

## How to cite
Andrade, L. H. C.; Lima, S. M. *pySolex-Foccus: focus and alignment assistant for the Sol'Ex spectroheliograph*
(v1.7.1). Zenodo, 2026. https://doi.org/10.5281/zenodo.25307562
