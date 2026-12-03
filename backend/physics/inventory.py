from dataclasses import dataclass

import numpy as np

from .nfc import attempt_read, tag_voltage


@dataclass
class Tag:
    uid: str
    distance: float          # metres from the reader
    angle_deg: float = 0.0   # tilt of the tag


def run_inventory(tags, frame_size=8, max_rounds=50, slot_time=1e-3, rng=None):
    """Identify tags with framed slotted ALOHA. Returns (identified, events)."""
    rng = rng or np.random.default_rng()
    remaining = list(tags)
    identified = []
    events = []
    t = 0.0

    for round_no in range(max_rounds):
        if not remaining:
            break

        # Only tags that harvest enough power (with fading) hear this round.
        active = [
            tag for tag in remaining
            if attempt_read(tag.distance, tag.angle_deg, rng=rng)
        ]

        # Each active tag picks a random slot in the frame.
        slots = {}
        for tag in active:
            slots.setdefault(int(rng.integers(frame_size)), []).append(tag)

        collisions = 0
        for slot in range(frame_size):
            occupants = slots.get(slot, [])
            if len(occupants) == 0:
                outcome = "empty"
            elif len(occupants) == 1:
                outcome = "read"
            else:
                outcome = "collision"
                collisions += 1

            voltage = None
            if outcome == "read":
                tag = occupants[0]
                voltage = float(tag_voltage(tag.distance, tag.angle_deg))
                identified.append(tag)
                remaining.remove(tag)

            events.append({
                "round": round_no,
                "slot": slot,
                "time_s": t,
                "outcome": outcome,
                "uids": [tg.uid for tg in occupants],
                "voltage": voltage,
            })
            t += slot_time

        # Estimate how many tags are left from collisions, size next frame.
        frame_size = max(4, round(2.39 * collisions))

    return identified, events