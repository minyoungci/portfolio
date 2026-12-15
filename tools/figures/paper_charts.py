"""Result charts for the paper research notes (content/papers/*.md), drawn in the site's dark style.

Every number is copied from the manuscript; the comment above each list says where.
Colours were checked for colour-blind separation against the figure surface #1c1a17:
  comparator #6f8fd0, this work #d9873a.

Usage (from the repo root): python tools/figures/paper_charts.py
Writes PNGs to public/images/papers/<slug>/. Needs matplotlib and the npm `pretendard` package.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
FONT_DIR = ROOT / "node_modules/pretendard/dist/public/static/alternative"
for f in ("Pretendard-Regular.ttf", "Pretendard-Medium.ttf", "Pretendard-SemiBold.ttf"):
    fm.fontManager.addfont(str(FONT_DIR / f))

BG = "#1c1a17"
INK = "#ebe5d9"
MUTED = "#9a9286"
FAINT = "#6f685f"
GRID = "#302d29"
BASE = "#6f8fd0"   # comparator
WORK = "#d9873a"   # this work

plt.rcParams.update({
    "font.family": "Pretendard",
    "font.size": 10.5,
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": FAINT,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "axes.facecolor": BG,
    "figure.facecolor": BG,
    "savefig.facecolor": BG,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
})
DPI = 175  # 9.12 in -> ~1600 px


def style(ax, xlabel):
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, labelsize=10.5, pad=8)
    ax.tick_params(axis="x", labelsize=9.5, color=FAINT)
    ax.set_xlabel(xlabel, fontsize=9.5, labelpad=8)


def panel_title(ax, text):
    ax.set_title(text, loc="left", fontsize=11, fontweight="semibold", color=INK, pad=12)


def save(fig, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    print("wrote", out)


# ---------------------------------------------------------------- 1. cross-sequence pretraining
def chart_cross_sequence(out):
    # Manuscript held-out table: frozen encoder + one linear layer (lesions), linear readout (A4).
    frozen = [  # label, MIM, this work, paired diff
        ("MS lesions · MSLesSeg (Dice)", 0.578, 0.634, "+0.055"),
        ("WM hyperintensities · WMH 2017 (Dice)", 0.645, 0.670, "+0.025"),
        ("Stroke lesions · ISLES 2022 (Dice)", 0.467, 0.487, "+0.020"),
        ("Hippocampal change · A4 (R²)", 0.468, 0.535, "+0.067"),
    ]
    # Manuscript dementia table: fine-tuned CN vs AD, fitted on ADNI, scored on a cohort unseen in pretraining.
    finetuned = [
        ("All training labels", 0.862, 0.887, "+0.025"),
        ("10% of training labels", 0.774, 0.814, "+0.041"),
    ]
    fig = plt.figure(figsize=(9.12, 5.9))
    gs = fig.add_gridspec(2, 1, height_ratios=[4, 2], hspace=0.95, left=0.33, right=0.93, top=0.86, bottom=0.09)
    for k, (rows, title, xlim) in enumerate([
        (frozen, "Frozen encoder, one linear layer on top", (0.40, 0.72)),
        (finetuned, "Fine-tuned for CN vs AD, scored on a cohort unseen in pretraining", (0.74, 0.92)),
    ]):
        ax = fig.add_subplot(gs[k])
        ys = list(range(len(rows)))[::-1]
        for y, (label, b, w, d) in zip(ys, rows):
            ax.plot([b, w], [y, y], color=FAINT, linewidth=2, solid_capstyle="round", zorder=1)
            ax.scatter([b], [y], s=70, color=BASE, edgecolor=BG, linewidth=2, zorder=3)
            ax.scatter([w], [y], s=70, color=WORK, edgecolor=BG, linewidth=2, zorder=3)
            ax.annotate(d, (w, y), xytext=(10, 0), textcoords="offset points", va="center",
                        fontsize=9.5, color=INK)
        ax.set_yticks(ys)
        ax.set_yticklabels([r[0] for r in rows], fontsize=10)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlim(*xlim)
        style(ax, "Dice or R²" if k == 0 else "AUROC")
        panel_title(ax, ("a  " if k == 0 else "b  ") + title)
    # legend (two series -> legend + direct value labels)
    handles = [
        plt.Line2D([], [], marker="o", linestyle="", markersize=8, color=BASE, label="MIM baseline (same encoder, data, updates)"),
        plt.Line2D([], [], marker="o", linestyle="", markersize=8, color=WORK, label="Cross-sequence pretraining (this work)"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, 0.985), ncol=2, frameon=False,
               fontsize=9.8, handletextpad=0.4, columnspacing=1.6, labelcolor=INK)
    save(fig, out)


# ---------------------------------------------------------------- 2. encoder attribution
def chart_attribution(out):
    # Manuscript results: local cross-contrast (GF01–GF03) and WMH proximity (GF05) estimates.
    local = [
        ("In-house cohort, one-time test (n = 178)", 0.152943, 0.142613, 0.162455),
        ("Held development set (n = 178)", 0.041125, 0.036847, 0.045384),
        ("External 3-site cohort, no refit (n = 60)", 0.055295, 0.049667, 0.061215),
    ]
    wmh = [
        ("WMH proximity, unconditioned", 0.070175, 0.036451, 0.105851),
        ("WMH proximity, conditioned (primary)", 0.060496, -0.011111, 0.133968),
        ("Actual minus donor patient", 0.009338, -0.011158, 0.029667),
    ]
    fig = plt.figure(figsize=(9.12, 6.3))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 3], hspace=0.85, left=0.33, right=0.93, top=0.87, bottom=0.09)
    for k, (rows, title, xlim) in enumerate([
        (local, "Local T1w→FLAIR complement beyond matched random encoders", (-0.02, 0.19)),
        (wmh, "Is that local gain tied to this patient's WMH lesions?", (-0.03, 0.19)),
    ]):
        ax = fig.add_subplot(gs[k])
        ys = list(range(len(rows)))[::-1]
        ax.axvline(0, color=MUTED, linewidth=1, linestyle=(0, (3, 3)), zorder=1)
        for y, (label, est, lo, hi) in zip(ys, rows):
            supported = lo > 0
            ax.plot([lo, hi], [y, y], color=WORK if supported else MUTED, linewidth=2,
                    solid_capstyle="round", zorder=2)
            ax.scatter([est], [y], s=72, zorder=3, linewidth=2,
                       color=WORK if supported else BG, edgecolor=WORK if supported else MUTED)
            ax.annotate(f"{est:+.3f}", (hi, y), xytext=(8, 0), textcoords="offset points", va="center",
                        fontsize=9.3, color=INK)
        ax.set_yticks(ys)
        ax.set_yticklabels([r[0] for r in rows], fontsize=10)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlim(*xlim)
        style(ax, "Pretrained − mean of 5 matched random encoders (95% CI)" if k == 0
              else "Gain–lesion-proximity coefficient (95% CI)")
        panel_title(ax, ("a  " if k == 0 else "b  ") + title)
    handles = [
        plt.Line2D([], [], marker="o", linestyle="-", markersize=7, color=WORK, label="CI excludes 0"),
        plt.Line2D([], [], marker="o", linestyle="-", markersize=7, color=MUTED, markerfacecolor=BG,
                   label="CI includes 0"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, 0.985), ncol=2, frameon=False,
               fontsize=9.8, handletextpad=0.5, columnspacing=1.6, labelcolor=INK)
    save(fig, out)


# ---------------------------------------------------------------- 3. research-agent selection
def chart_found_kept(out):
    # Paper §4.1–4.2 and Fig. 2c,d: episodes in which an optimum was found / kept by the final readout.
    rows = [
        ("Exp. 1 · nine LLM selectors", 36, 0, 72),
        ("Exp. 1 · GP-EI (reference)", 0, 0, 8),
        ("Exp. 2 · Astra", 16, 14, 16),
        ("Exp. 2 · Opus 5", 16, 14, 16),
        ("Exp. 2 · GP-EI (reference)", 10, 8, 16),
    ]
    fig, ax = plt.subplots(figsize=(9.12, 4.3))
    fig.subplots_adjust(left=0.27, right=0.93, top=0.84, bottom=0.14)
    ys = list(range(len(rows)))[::-1]
    h = 0.34
    for y, (label, found, kept, n) in zip(ys, rows):
        for dy, v, c in ((h / 2 + 0.02, found, BASE), (-h / 2 - 0.02, kept, WORK)):
            pct = 100 * v / n
            ax.barh(y + dy, max(pct, 0.6), height=h, color=c, zorder=2)
            ax.annotate(f"{v}/{n}", (max(pct, 0.6), y + dy), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=9.3, color=INK)
    ax.axhline(2.5, color=FAINT, linewidth=0.8)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax.set_xlim(0, 108)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    style(ax, "Share of episodes")
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=BASE, label="Found an optimum (search)"),
        plt.Rectangle((0, 0), 1, 1, color=WORK, label="Kept it in the final answer (readout)"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, 0.985), ncol=2, frameon=False,
               fontsize=9.8, handletextpad=0.5, columnspacing=1.6, labelcolor=INK)
    save(fig, out)


if __name__ == "__main__":
    pub = ROOT / "public/images/papers"
    chart_cross_sequence(pub / "cross-sequence-pretraining-brain-mri/results.png")
    chart_attribution(pub / "spatial-correspondence-brain-mri-encoders/attribution.png")
    chart_found_kept(pub / "research-agent-experiment-selection/found-kept.png")
