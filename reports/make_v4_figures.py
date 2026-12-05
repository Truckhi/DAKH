"""Replot saved report data with legible Vietnamese labels; research files stay untouched."""
from __future__ import annotations

import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
DEST = ROOT / "reports" / "figures" / "v4"
DEST.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 11,
                     "axes.labelsize": 10, "figure.dpi": 150, "savefig.dpi": 220})


def save(fig, name):
    fig.savefig(DEST / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# Diagram: the same six stages shown in v3, laid out as a readable sequence.
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
stages = [
    (1.2, 3.1, "Dữ liệu\nFLoRA"),
    (5.0, 3.1, "Chuẩn bị và\nkhám phá dữ liệu"),
    (8.8, 3.1, "Đặc trưng\nB / P / S / A"),
    (8.8, 1.0, "Mô hình cơ sở\nvà cải tiến"),
    (5.0, 1.0, "So sánh\nE0–E7"),
    (1.2, 1.0, "Giải thích\nvà kiểm định"),
]
for x, y, label in stages:
    ax.text(x, y, label, ha="center", va="center", fontsize=11, weight="semibold",
            bbox={"boxstyle": "round,pad=0.65", "fc": "#edf3f8", "ec": "#2d5878", "lw": 1.2})
for a, b in [(0, 1), (1, 2), (3, 4), (4, 5)]:
    x1, y1, _ = stages[a]; x2, y2, _ = stages[b]
    direction = 1 if x2 > x1 else -1
    ax.annotate("", xy=(x2 - direction * 1.03, y2), xytext=(x1 + direction * 1.03, y1),
                arrowprops={"arrowstyle": "->", "lw": 1.4, "color": "#2d5878"})
ax.annotate("", xy=(8.8, 1.5), xytext=(8.8, 2.6),
            arrowprops={"arrowstyle": "->", "lw": 1.4, "color": "#2d5878"})
save(fig, "process_flow.png")


# Saved notebook tables provide exact displayed EDA counts without reading the
# seven-million-row trace again.
nb = json.loads((ROOT / "notebooks" / "03_eda_FIXED.ipynb").read_text(encoding="utf-8"))
def notebook_table(cell, output):
    markup = nb["cells"][cell]["outputs"][output]["data"]["text/html"]
    return pd.read_html(io.StringIO("".join(markup)))[0]

scores = pd.read_excel(ROOT / "data/raw/5.4_proposal_and_score.xlsx", usecols=["proposal_score"])["proposal_score"].dropna()
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
axs[0].hist(scores, bins=20, color="#d75b43", edgecolor="white")
axs[0].set(title="Phân bố điểm bài đề xuất", xlabel="Điểm bài đề xuất", ylabel="Số sinh viên")
axs[1].boxplot(scores, vert=False)
axs[1].set(title="Biểu đồ hộp của điểm bài đề xuất", xlabel="Điểm bài đề xuất", yticks=[])
fig.tight_layout(); save(fig, "eda_score_distribution.png")

prompts = pd.read_excel(ROOT / "data/raw/5.1_dialogue data.xlsx", usecols=["user_id"]).groupby("user_id").size()
codes = notebook_table(5, 1)
fig, axs = plt.subplots(2, 1, figsize=(9, 8), gridspec_kw={"height_ratios": [1, 1.7]})
axs[0].hist(prompts, bins=25, color="#d75b43", edgecolor="white")
axs[0].set(title="Số lượt hỏi của mỗi sinh viên", xlabel="Số lượt hỏi", ylabel="Số sinh viên")
axs[1].barh(codes["label"].iloc[::-1], codes["frequency"].iloc[::-1], color="#d75b43")
axs[1].set(title="Tần suất các nhãn ý định trong dữ liệu", xlabel="Số lượt hỏi", ylabel="Nhãn gốc")
fig.tight_layout(); save(fig, "eda_dialogue_intents.png")

actions = notebook_table(8, 0)
fig, axs = plt.subplots(2, 1, figsize=(9, 8.5))
axs[0].barh(actions.behavior.iloc[::-1], actions.frequency.iloc[::-1], color="#d75b43")
axs[0].set(title="Tần suất các nhóm hành động", xlabel="Số sự kiện", ylabel="Nhóm hành động")
axs[1].barh(actions.behavior.iloc[::-1], actions.mean_per_user.iloc[::-1], color="#d75b43")
axs[1].set(title="Số sự kiện trung bình trên sinh viên có dữ liệu", xlabel="Sự kiện / sinh viên", ylabel="Nhóm hành động")
fig.tight_layout(); save(fig, "eda_process_actions.png")

ablation = pd.read_csv(OUT / "phase7_ablation_results.csv").sort_values("experiment_id")
baseline = pd.read_csv(OUT / "baseline_model_results.csv")
dummy_mae = float(baseline.loc[baseline.model.eq("Dummy"), "mean_MAE"].iloc[0])
fig, ax = plt.subplots(figsize=(9, 4.7))
x = np.arange(len(ablation)); y = ablation.mean_MAE.to_numpy()
ax.scatter(x, y, c=["#d36b38" if code == "E5" else "#326a9b" for code in ablation.experiment_id], s=95, zorder=3)
ax.axhline(dummy_mae, color="#555", ls="--", lw=1, label="Mốc Dummy")
ax.set(xlabel="Cấu hình đặc trưng", ylabel="MAE trung bình trên 25 fold (điểm)", ylim=(1.503, 1.535))
ax.set_xticks(x, ablation.experiment_id); ax.grid(axis="y", alpha=.2); ax.legend()
for pos, value in zip(x, y): ax.text(pos, value + .0008, f"{value:.4f}", ha="center", fontsize=8)
fig.tight_layout(); save(fig, "ablation_mean_mae.png")

perm = pd.read_csv(OUT / "phase8_permutation_summary.csv")
top = perm.query("experiment_id == 'E5'").nlargest(15, "mean_importance_MAE").iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(top.feature_name, top.mean_importance_MAE, color="#39789b")
ax.axvline(0, color="black", lw=.8)
ax.set(xlabel="Mức tăng MAE sau hoán vị (điểm)", title="E5: 15 đặc trưng có tín hiệu lớn nhất")
fig.tight_layout(); save(fig, "importance_top_features.png")

names = top.tail(10).feature_name.tolist()
coeff = pd.read_csv(OUT / "phase8_ridge_coefficients.csv")
co = coeff.loc[coeff.experiment_id.eq("E5") & coeff.feature_name.isin(names)]
fig, ax = plt.subplots(figsize=(10, 6))
ax.boxplot([co.loc[co.feature_name.eq(name), "coefficient_standardized"] for name in names],
           vert=False, tick_labels=names)
ax.axvline(0, color="black", lw=.8)
ax.set(xlabel="Hệ số Ridge trên đặc trưng đã chuẩn hóa (điểm)", title="E5: hệ số qua 25 fold")
fig.tight_layout(); save(fig, "coefficient_stability.png")

group = pd.read_csv(OUT / "phase8_group_importance.csv")
summary = group.groupby(["experiment_id", "feature_group"], sort=True).importance_MAE.mean().reset_index()
summary["label"] = summary.experiment_id + " / " + summary.feature_group
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(summary.label, summary.importance_MAE, color="#658d72")
ax.axvline(0, color="black", lw=.8)
ax.set(xlabel="Mức tăng MAE sau hoán vị theo nhóm (điểm)", title="Tín hiệu hoán vị theo nhóm đặc trưng")
fig.tight_layout(); save(fig, "importance_groups.png")

errors = pd.read_csv(OUT / "phase8_student_errors.csv")
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(errors.delta_E5_vs_E0, bins=30, color="#537ba0", alpha=.8)
ax.axvline(0, color="black", lw=.8)
ax.axvline(errors.delta_E5_vs_E0.mean(), color="#a14343", label="Trung bình")
ax.set(xlabel="Chênh lệch MAE E5 − E0 theo sinh viên (điểm)", ylabel="Số sinh viên",
       title="Sai số ghép theo sinh viên; âm nghiêng về E5")
ax.legend(); fig.tight_layout(); save(fig, "student_delta.png")

# Reproduce only the saved figure's conditional resampling, in the exact
# candidate order and with the recorded seed. No new inferential result is made.
rng = np.random.default_rng(202608)
bootstrap_dummy = None
for reference in ("E0", "Dummy", "E7"):
    values = errors[f"delta_E5_vs_{reference}"].to_numpy()
    draws = np.array([values[rng.integers(0, len(values), len(values))].mean() for _ in range(2000)])
    if reference == "Dummy": bootstrap_dummy = draws
record = pd.read_csv(OUT / "phase8_bootstrap_uncertainty.csv")
observed = record.loc[record.reference.eq("Dummy"), "observed_delta_MAE"].iloc[0]
assert abs(bootstrap_dummy.mean() - observed) < .01
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(bootstrap_dummy, bins=35, color="#537ba0", alpha=.8)
ax.axvline(0, color="black", lw=.8); ax.axvline(observed, color="#a14343", label="Quan sát")
ax.set(xlabel="Chênh lệch MAE bootstrap E5 − Dummy (điểm)", ylabel="Số mẫu lặp",
       title="Phân bố bootstrap có điều kiện theo sinh viên")
ax.legend(); fig.tight_layout(); save(fig, "bootstrap_dummy.png")

score_group = pd.read_csv(OUT / "phase8_score_group_error.csv")
pivot = score_group.pivot(index="score_group", columns="model", values="mean_student_OOF_MAE").loc[
    ["Low", "Middle", "High"], ["E0", "E5", "E7", "Dummy"]]
fig, ax = plt.subplots(figsize=(9, 5))
pivot.plot.bar(ax=ax, rot=0)
ax.set(xlabel="Vùng điểm thật", ylabel="MAE trung bình theo sinh viên (điểm)", title="Sai số theo vùng điểm thật")
ax.set_xticklabels(["Thấp", "Trung bình", "Cao"])
fig.tight_layout(); save(fig, "score_groups.png")

folds = pd.read_csv(OUT / "phase8_fold_robustness.csv")
pairs = [("E5", "E0"), ("E7", "E0"), ("E5", "E7"), ("E5", "Dummy")]
data = [folds.loc[folds.candidate.eq(a) & folds.reference.eq(b), "delta_MAE"] for a, b in pairs]
fig, ax = plt.subplots(figsize=(9, 5))
ax.boxplot(data, tick_labels=[f"{a} − {b}" for a, b in pairs]); ax.axhline(0, color="black", lw=.8)
ax.set(ylabel="Chênh lệch MAE ghép theo fold (điểm)", title="Chênh lệch theo fold; các fold lặp có chung sinh viên")
fig.tight_layout(); save(fig, "fold_deltas.png")
print("Created 11 report-only figures")
