import os

import csv

import numpy as np

from backend.physics.nfc import attempt_read, tag_voltage

ATTEMPTS = 6  # polling attempts per session

# Each scenario describes how a session of ATTEMPTS reads behaves.
#   distance_cm : range of the card/device distance from the reader
#   max_tilt    : maximum tilt angle (degrees)
#   tremor_cm   : how much the distance wobbles between attempts
#   v_noise     : relative noise on the measured signal amplitude
#   rt_jitter   : attempt-to-attempt jitter of the response time (µs)
#   relay_us    : mean extra delay added by a relay link (µs), 0 = none
SCENARIOS = {
    "normal":   dict(distance_cm=(0.5, 4.0), max_tilt=45, tremor_cm=0.30,
                     v_noise=0.03,  rt_jitter=3.0,  relay_us=0.0),
    "relay":    dict(distance_cm=(0.5, 4.0), max_tilt=45, tremor_cm=0.30,
                     v_noise=0.08,  rt_jitter=25.0, relay_us=300.0),
    "replay":   dict(distance_cm=(0.5, 4.0), max_tilt=45, tremor_cm=0.02,
                     v_noise=0.002, rt_jitter=0.3,  relay_us=0.0),
    "skimming": dict(distance_cm=(4.5, 7.0), max_tilt=60, tremor_cm=0.50,
                     v_noise=0.05,  rt_jitter=3.0,  relay_us=0.0),
}

FEATURES = ["mean_voltage", "std_voltage", "mean_rt_us", "std_rt_us", "success_rate"]


def make_session(scenario, rng):
    """Simulate one session and return its feature row (a dict)."""
    p = SCENARIOS[scenario]
    while True:
        d = rng.uniform(*p["distance_cm"]) / 100          # metres
        angle = rng.uniform(0, p["max_tilt"])
        rt_base = rng.uniform(80, 400)                     # each card has its own speed
        volts, rts = [], []

        for _ in range(ATTEMPTS):
            d_i = max(0.001, d + rng.normal(0, p["tremor_cm"]) / 100)
            if attempt_read(d_i, angle, rng=rng):
                volts.append(float(tag_voltage(d_i, angle)) * rng.normal(1.0, p["v_noise"]))
                rt = rt_base + rng.normal(0, p["rt_jitter"])
                if p["relay_us"]:
                    rt += rng.exponential(p["relay_us"])
                rts.append(rt)

        if volts:                                          # keep sessions with >= 1 read
            return {
                "mean_voltage": float(np.mean(volts)),
                "std_voltage": float(np.std(volts)),
                "mean_rt_us": float(np.mean(rts)),
                "std_rt_us": float(np.std(rts)),
                "success_rate": len(volts) / ATTEMPTS,
                "label": scenario,
            }


def generate_dataset(n_per_class=500, seed=0):
    rng = np.random.default_rng(seed)
    return [make_session(name, rng) for name in SCENARIOS for _ in range(n_per_class)]


def save_csv(rows, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURES + ["label"])
        writer.writeheader()
        writer.writerows(rows)