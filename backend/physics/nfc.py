import numpy as np
import math

MU_0 = 4 * np.pi * 1e-7      # vacuum permeability (H/m)
FREQ = 13.56e6               # NFC carrier frequency (Hz)
OMEGA = 2 * np.pi * FREQ


def reader_field(d, reader_radius=0.03, reader_turns=3, current=0.5):
    """Magnetic field B (tesla) on the reader coil's axis at distance d (m)."""
    R = reader_radius
    return MU_0 * reader_turns * current * R**2 / (2 * (R**2 + d**2) ** 1.5)


def tag_voltage(d, angle_deg=0.0, tag_radius=0.02, tag_turns=5, **reader_kwargs):
    """Peak voltage (V) induced in the tag coil at distance d (m) and tilt angle."""
    area = np.pi * tag_radius**2
    B = reader_field(d, **reader_kwargs)
    return OMEGA * tag_turns * area * B * np.abs(np.cos(np.radians(angle_deg)))


def can_read(d, angle_deg=0.0, threshold=2.0, **kwargs):
    """True if the tag harvests enough voltage to power up."""
    return tag_voltage(d, angle_deg, **kwargs) >= threshold

_erf = np.vectorize(math.erf)


def read_probability(d, angle_deg=0.0, threshold=2.0, noise_db=3.0, **kwargs):
    """Probability (0-1) that a read succeeds, given random signal fading."""
    v = np.maximum(tag_voltage(d, angle_deg, **kwargs), 1e-12)
    margin_db = 20 * np.log10(v / threshold)
    return 0.5 * (1 + _erf(margin_db / (noise_db * math.sqrt(2))))


def attempt_read(d, angle_deg=0.0, rng=None, **kwargs):
    """Simulate one read attempt: True (success) or False (fail)."""
    rng = rng or np.random.default_rng()
    return bool(rng.random() < read_probability(d, angle_deg, **kwargs))