# RFID-Twin

![CI](https://github.com/dhumketuShivam/rfid-twin/actions/workflows/ci.yml/badge.svg)

A physics-based digital twin of RFID/NFC systems with AI-powered attack detection. Everything is simulated, so no hardware is needed: a simulator models how an NFC reader and tag interact, generates normal and attack traffic, and a FastAPI service with two ML models detects attacks in real time on a React dashboard.

![Dashboard](docs/dashboard.png)

## Quick start
```
docker compose up --build
```
Dashboard: http://localhost:8080 · API docs: http://localhost:8000/docs

## Architecture
```mermaid
flowchart LR
    SIM["Session simulator<br/>(NFC physics + attack scenarios)"] --> API
    subgraph BE["FastAPI backend"]
        API["REST + WebSocket"]
        DET["Detector<br/>Random Forest + Isolation Forest"]
        DB[("SQLite")]
        API --> DET
        API --> DB
    end
    API -- "live sessions + alerts" --> UI["React dashboard"]
```
Each session is simulated, analysed by both models, stored, and pushed to the dashboard over a WebSocket. A session raises an **alert** if either model flags it.

## How it works

### 1. NFC physics model
- Field on the reader coil axis: `B = μ0·N·I·R² / (2·(R² + d²)^(3/2))`
- Voltage induced in the tag coil (Faraday's law): `V = ω · N_tag · A_tag · B · cos(θ)`, with `ω = 2π · 13.56 MHz`
- A tag powers up if `V` exceeds a threshold. Parameters are tuned so the read range at 0° tilt is about 5 cm, typical of NFC readers.
- Random signal fading (in dB) turns the hard cutoff into a realistic gray zone.

![Tag voltage vs distance](docs/tag_voltage.png)
![Read probability](docs/read_probability.png)

### 2. Multi-tag anti-collision
Framed slotted ALOHA with an adaptive frame size (estimated from the number of collisions). Efficiency peaks around 0.4 for 5-15 tags and settles near 0.33 for larger crowds, close to the theoretical 1/e limit.

![Anti-collision efficiency](docs/anticollision_efficiency.png)

### 3. Attack simulation
A session is 6 polling attempts by a reader. Four scenarios are simulated, each summarised by five features (mean and spread of signal voltage, mean and jitter of response time, success rate):

| Scenario | What changes physically |
|---|---|
| **normal** | Card held 0.5-4 cm away, small hand tremor, steady response time |
| **relay** | A relay link adds random delay and jitter, plus extra amplitude noise |
| **replay** | A recorded response played from a fixed device: unnaturally stable signal and timing |
| **skimming** | Probing from 4.5-7 cm, near the edge of the range: weak signal, many failed attempts |

![Attack scenarios](docs/attack_scenarios.png)

### 4. Detection models
| Model | Trained on | Result (30% held-out test set) |
|---|---|---|
| Random Forest (supervised) | All four labelled scenarios | 99.3% accuracy; the only errors confuse normal and skimming |
| Isolation Forest (unsupervised) | Normal sessions only | Precision 0.995, recall 0.807, F1 0.891 with log-scaled jitter features (F1 0.651 on raw features) |

Per-scenario share flagged by the Isolation Forest: normal 1.3%, relay 54%, replay 100%, skimming 88%. Log-scaling the jitter features raised replay detection from 19% to 100%, because jitter spans several orders of magnitude.

![Confusion matrix](docs/confusion_matrix.png)
![Anomaly detection](docs/anomaly_detection.png)

### 5. Backend API
| Endpoint | Purpose |
|---|---|
| `GET /health` | Service status |
| `POST /simulate` | Simulate one session of a chosen scenario, analyse it, store it |
| `GET /sessions` | Recent sessions, newest first |
| `GET /stats` | Per scenario: session count and alerts raised |
| `WS /ws/stream` | Live stream of analysed sessions (about 85% normal, 5% each attack) |

### 6. Dashboard
React (Vite) app with a live feed, alert counters, false-alarm rate, and a per-scenario alert-rate chart. Buttons inject an attack on demand. A real attack that raises no alert is shown as **MISSED**, so failures stay visible.

## Tech stack
Python, NumPy, scikit-learn, pandas · FastAPI, WebSockets, SQLite · React, Vite, Recharts · pytest · Docker Compose · GitHub Actions CI

## Project structure
```
backend/
  physics/      nfc.py (field and read model), inventory.py (slotted ALOHA)
  simulation/   scenarios.py (attack sessions and dataset generator)
  ml/           models.py (detectors)
  api/          main.py, db.py, detection.py
frontend/       React dashboard
tests/          pytest suite
experiment*.py  scripts that generate the figures in docs/
```

## Run without Docker
```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.api.main:app --reload
```
In a second terminal:
```
cd frontend
npm install
npm run dev                     # http://localhost:5173
```
Run the tests with `python -m pytest -v`. To regenerate the figures, run `experiment.py` through `experiment4.py` in order, then `experiment5.py` (it needs the dataset that `experiment4.py` creates).

## Limitations
- The data is synthetic. Scenario parameters are assumptions, not measurements from real hardware, and the threat model is simplified.
- The simulated attacks are easier to separate than real traffic would be.
- The anomaly detector still misses about half of relay attacks (54% detected).
- No authentication, and SQLite instead of a production database.

## Roadmap
- [x] NFC physics model and tests
- [x] Probabilistic reads and multi-tag anti-collision
- [x] Attack simulator and dataset generator
- [x] ML detection (Random Forest, Isolation Forest)
- [x] FastAPI backend with live WebSocket stream
- [x] React dashboard
- [x] Docker Compose and CI
- [ ] Stronger relay detection (autoencoder or other detectors)
- [ ] PostgreSQL and authentication
- [ ] Validation against captures from real hardware

## Author
Your Name · [LinkedIn](https://linkedin.com/in/shivam-javeri-433823239) · [GitHub](https://github.com/dhumketuShivam)