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
| Width of the spectral lines (spectral axis) | focus of the camera lens |
| Width of the dust lines on the slit (slit axis) | focus of the collimator and astigmatism |
| Width of the solar limb (limb in the middle of the slit) | telescope focus |
| Thickness of the slit image in order 0 | camera lens focus without the dispersion of the grating |

The results are shown as plots and **V-curves** (width × time while the focus is being turned): the minimum of each
curve is the best focus. A text diagnosis tells you what to adjust.

## Requirements
- SharpCap 4.x **Pro** (scripting)
- Monochrome camera supported by SharpCap (tested with a QHY183M)

## Installation
> **⬇ Download:** open [pySolex_Foccus.py](https://github.com/luishca-lab/pySolex-Foccus/blob/main/pySolex_Foccus.py) and click the **Download raw file** icon (down arrow, top right).

1. Download `pySolex_Foccus.py` (link above). The icon is embedded.
2. In SharpCap: **Scripting → Run Script…** and select the file. **The window opens by itself.**
3. A **pySolex-Foccus** button is also added to the SharpCap toolbar, to open the window again. If you do not see it, look
   behind the small arrow at the right end of the toolbar.
   To load the script every time: **File → SharpCap Settings → Startup Scripts** (untick *Open this window when the
   script runs* if you only want the button).

## Quick start
> Never look at the Sun through the telescope or an unfiltered guide scope.

**Before you start**
- **ROI:** use a taller ROI than for imaging (about 240 rows at bin 1), so that it includes fine spectral lines.
- **Exposure:** shorter than for imaging. The continuum must not be saturated.
- **Focal lengths:** type those of your collimator, camera lens and telescope. They are remembered.

1. Sun stationary on the slit, Hα line in the center of the ROI. Click **▶ Start**.
2. Click **Reset history** and slowly turn the **camera lens focus**, passing through the best point: the minimum of the
   blue curve is the focus.
3. If the minima of the lines (blue) and of the dust (orange) do not coincide, adjust the **collimator** and repeat.
   If there is no visible dust on the slit, the collimator cannot be checked with the script.
4. Focus the **telescope**: move the Sun along the slit until one edge is near the middle of the frame, then
   - **by hand:** click **Reset history**, turn the focus and look for the minimum of the red curve; or
   - **with a motor:** use the autofocus (below).
5. **Order 0 mode** (grating as a mirror) measures the thickness of the slit image.
6. Click **■ Stop** and close the window before running a scanning script, such as
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Telescope autofocus
Needs a motor focuser connected to SharpCap, already close to focus.

<img src="window_autofocus.png" width="700" alt="Telescope autofocus">

1. Click **■ Stop** and check *Step*, *Points*, *Frames/point* and *Backlash* (in focuser steps).
2. Click **▶ Telescope autofocus**. The script shows the range the motor will cover and **asks for confirmation**.
3. It measures the solar limb at each point, always moving in the same direction, and stops at the sharpest one.

- **■ Stop** interrupts it. The motor never leaves the range you confirmed.
- If the result is not better than at the start, the focuser goes back to the initial position.
- *Step*: if the curve is flat, increase it; if the edge is lost at the ends, reduce it. *Backlash* must be larger than the
  real backlash of your focuser (large for mirror focusing).
- In bad seeing, use more frames per point.

> **New feature, tested only in simulation so far.** Stay next to the telescope the first time and start with a small range.

## Default parameters
Editable in the window and remembered: pixel, binning, slit 7 µm, collimator 80 mm, camera lens 125 mm, telescope focal
length 500 mm, seeing 3″ and the autofocus values. Fixed at the top of the script (`DEFAULTS`): grating 2400 lines/mm and
diffraction angle 38° (Sol'Ex).

## Changelog
**v1.8.0**
- **Telescope autofocus** with a motor focuser connected to SharpCap.
- The window opens by itself when the script runs, and only one window can be open.
- *Stop*: the original SharpCap output format is checked after being restored, with a warning if it could not be.
- New fields for the focal lengths of the collimator and camera lens; the values are remembered.
- Clearer notes about the ROI height, the exposure and the solar edge.
- The limb plot now compares with the best limb seen.
- Fixed: the window said that all was close to best focus even when there was no solar edge to check the telescope.
- Thanks to **K. M. Harrison** for testing v1.7.1 and for his suggestions.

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
(v1.8.0). Zenodo, 2027. https://doi.org/10.5281/zenodo.25307562
