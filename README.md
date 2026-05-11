# Équations différentielles & Analyse numérique

[![GitHub](https://img.shields.io/badge/Repo-Équations%20différentielles%20%26%20Analyse%20numérique-blue)](https://github.com/AnasLtaief/Equations-differentielles-Analyse-numerique)

Interactive numerical analysis project exploring differential equations and numerical methods applied to radar systems.

## Features

- **RK4 Simulation** — Ballistic projectile trajectory with aerodynamic drag. Adjust velocity, launch angle, drag coefficient, mass, and time step.
- **Kalman Filter** — Radar target tracking with noisy measurements. Tune measurement noise, process noise, and sampling rate.
- **FFT Spectral Analysis** — Frequency detection in noisy radar signals. Configure up to 3 target frequencies, noise level, and sampling frequency.
- **Interactive Web UI** — Flask-based interface with real-time parameter adjustment and PNG plots.
- **Report & Presentation generation** — Auto-generate Word (.docx) reports and PowerPoint (.pptx) presentations.

## Getting Started

```bash
pip install flask numpy matplotlib scipy python-pptx python-docx
python app.py
```

Open http://127.0.0.1:5000 in your browser.

To regenerate the report or presentation:
```bash
python generate_report.py
python generate_presentation.py
```

## Project Structure

| File | Purpose |
|------|---------|
| `app.py` | Flask web app with interactive UI |
| `radar_simulation.py` | Core numerical simulations (CLI) |
| `generate_report.py` | Word document generator |
| `generate_presentation.py` | PowerPoint generator |
| `figures/` | Generated plot images |

## Tech Stack

Python, NumPy, SciPy, Matplotlib, Flask, python-pptx, python-docx

---

Projet réalisé dans le cadre du module **Analyse Numérique et Équations Différentielles** — Mai 2026
