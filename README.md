# RFID-Twin

![CI](https://github.com/dhumketuShivam/rfid-twin/actions/workflows/ci.yml/badge.svg)

A physics-based digital twin of RFID/NFC systems with AI-powered attack detection. Everything is simulated, so no hardware is needed.

## What it does (so far)
- **NFC physics model:** magnetic field of the reader coil, voltage induced in the tag coil (Faraday's law), tilt dependence, and a power-up threshold
- **Probabilistic reads:** random signal fading in dB creates a realistic "gray zone" at the edge of the range
- **Anti-collision:** framed slotted ALOHA with adaptive frame size for many tags in the field

## Physics
- Field on the reader axis: `B = μ0·N·I·R² / (2·(R² + d²)^(3/2))`
- Tag voltage: `V = ω · N_tag · A_tag · B · cos(θ)`, with `ω = 2π · 13.56 MHz`
- Calibrated so the read range at 0° tilt is about 5 cm, matching typical NFC readers

![Tag voltage vs distance](docs/tag_voltage.png)
![Read probability](docs/read_probability.png)
![Anti-collision efficiency](docs/anticollision_efficiency.png)
![Attack scenarios](docs/attack_scenarios.png)

## Run it
```
python -m venv .venv
.venv\Scripts\activate
pip install numpy matplotlib pytest
python -m pytest -v
python experiment.py
```

## Roadmap
- [x] NFC physics model and tests
- [x] Probabilistic read model
- [x] Multi-tag anti-collision
- [x] Attack simulator (relay, replay, skimming)
- [x] ML attack detection
- [x] FastAPI backend with live event stream
- [x] React dashboard
- [ ] Docker, CI, demo video

## Attack simulation and detection
Simulated sessions (6 reads each) for four scenarios: normal, relay, replay, skimming. This is a simplified threat model with assumed parameters, not measured data.

![Attack scenarios](docs/attack_scenarios.png)

| Model | Result |
|---|---|
| Random Forest (supervised) | ~99% accuracy; the only errors confuse normal and skimming at the edge of the range |
| Isolation Forest (trained on normal sessions only) | F1 0.65 on raw features, 0.89 with log-scaled jitter features |

![Confusion matrix](docs/confusion_matrix.png)
![Anomaly detection](docs/anomaly_detection.png)

**Limitations:** relay attacks are still only partly detected by the anomaly detector (about 54%), and the synthetic data is easier to separate than real traffic.

## React dashboard with live feed, stats and chart

![Dashboard](docs/dashboard.png)