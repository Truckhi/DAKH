"""Export saved EDA notebook images and plot saved Phase 7 metrics only.

No raw source, notebook, model, or historical output is changed.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "reports" / "figures"


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    notebook = json.loads((ROOT / "notebooks" / "03_eda_FIXED.ipynb").read_text(encoding="utf-8"))
    names = {3: "eda_score_distribution.png", 5: "eda_dialogue_intents.png", 8: "eda_process_actions.png", 13: "eda_correlations.png"}
    for cell_index, name in names.items():
        images = [o["data"]["image/png"] for o in notebook["cells"][cell_index].get("outputs", []) if "image/png" in o.get("data", {})]
        if not images:
            raise ValueError(f"No saved image/png in Phase 3 cell {cell_index}")
        payload = images[0]
        if isinstance(payload, list):
            payload = "".join(payload)
        (DEST / name).write_bytes(base64.b64decode(payload))

    data = pd.read_csv(ROOT / "outputs" / "phase7_ablation_results.csv").sort_values("experiment_id")
    baseline = pd.read_csv(ROOT / "outputs" / "baseline_model_results.csv")
    dummy_mae = float(baseline.loc[baseline["model"].eq("Dummy"), "mean_MAE"].iloc[0])
    fig, ax = plt.subplots(figsize=(9, 4.7))
    colors = ["#326a9b" if code != "E5" else "#d36b38" for code in data["experiment_id"]]
    x = list(range(len(data)))
    ax.scatter(x, data["mean_MAE"], c=colors, s=95, zorder=3)
    ax.axhline(dummy_mae, color="#555", linestyle="--", linewidth=1, label="Dummy (Phase 5)")
    ax.set_ylabel("Mean outer-fold MAE (score points)")
    ax.set_xlabel("Ablation configuration")
    ax.set_xticks(x, data["experiment_id"])
    ax.set_ylim(1.503, 1.535)
    ax.grid(axis="y", alpha=0.2)
    ax.legend(loc="upper right")
    for pos, val in zip(x, data["mean_MAE"]):
        ax.text(pos, val + 0.0008, f"{val:.4f}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(DEST / "ablation_mean_mae.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
