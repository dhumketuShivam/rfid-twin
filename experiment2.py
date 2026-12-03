import numpy as np
import matplotlib.pyplot as plt
from backend.physics.nfc import read_probability

d = np.linspace(0.001, 0.10, 300)
for noise in [1, 3, 6]:
    plt.plot(d * 100, read_probability(d, noise_db=noise), label=f"noise σ = {noise} dB")

plt.xlabel("Distance (cm)")
plt.ylabel("Read probability")
plt.title("NFC read probability vs distance")
plt.legend()
plt.grid(True)
plt.savefig("docs/read_probability.png", dpi=150, bbox_inches="tight")
plt.show()