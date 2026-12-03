import numpy as np
import matplotlib.pyplot as plt
from backend.physics.nfc import tag_voltage

d = np.linspace(0.001, 0.10, 200)        # 0 to 10 cm
for angle in [0, 30, 60, 80]:
    plt.plot(d * 100, tag_voltage(d, angle), label=f"{angle}° tilt")

plt.axhline(2.0, color="red", linestyle="--", label="power-up threshold")
plt.xlabel("Distance (cm)")
plt.ylabel("Induced tag voltage (V)")
plt.title("NFC tag voltage vs distance and tilt")
plt.legend()
plt.grid(True)
plt.savefig("docs/tag_voltage.png", dpi=150, bbox_inches="tight")
plt.show()