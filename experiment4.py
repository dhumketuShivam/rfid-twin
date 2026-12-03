import matplotlib.pyplot as plt
from backend.simulation.scenarios import SCENARIOS, generate_dataset, save_csv

rows = generate_dataset(n_per_class=500, seed=0)
save_csv(rows, "data/sessions.csv")

colors = {"normal": "tab:blue", "relay": "tab:orange",
          "replay": "tab:green", "skimming": "tab:red"}

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for label in SCENARIOS:
    subset = [r for r in rows if r["label"] == label]
    axes[0].scatter([r["mean_voltage"] for r in subset],
                    [r["success_rate"] for r in subset],
                    s=10, alpha=0.5, color=colors[label], label=label)
    axes[1].scatter([r["mean_rt_us"] for r in subset],
                    [r["std_rt_us"] for r in subset],
                    s=10, alpha=0.5, color=colors[label], label=label)

axes[0].set_xlabel("Mean signal voltage (V)")
axes[0].set_ylabel("Success rate")
axes[0].set_title("Signal strength vs read success")
axes[1].set_xlabel("Mean response time (µs)")
axes[1].set_ylabel("Response-time jitter (µs, log scale)")
axes[1].set_yscale("log")
axes[1].set_title("Timing: mean vs jitter")
for ax in axes:
    ax.grid(True)
    ax.legend()

plt.tight_layout()
plt.savefig("docs/attack_scenarios.png", dpi=150, bbox_inches="tight")
plt.show()