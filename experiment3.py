import numpy as np
import matplotlib.pyplot as plt
from backend.physics.inventory import Tag, run_inventory

counts = list(range(1, 51))
efficiency = []
for n in counts:
    runs = []
    for seed in range(30):
        tags = [Tag(uid=f"T{i}", distance=0.01) for i in range(n)]
        identified, events = run_inventory(tags, rng=np.random.default_rng(seed))
        runs.append(len(identified) / len(events))
    efficiency.append(np.mean(runs))

plt.plot(counts, efficiency)
plt.axhline(1 / np.e, color="red", linestyle="--", label="slotted ALOHA limit (1/e ≈ 0.37)")
plt.xlabel("Number of tags in the field")
plt.ylabel("Efficiency (tags identified per slot)")
plt.title("Anti-collision efficiency")
plt.legend()
plt.grid(True)
plt.savefig("docs/anticollision_efficiency.png", dpi=150, bbox_inches="tight")
plt.show()