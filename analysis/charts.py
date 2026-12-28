"""Render the two figures used in the report from measured values."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from .summarize import summarize

OUT = Path("results/charts")
COLORS = ["#f7b19b", "#ffd28a", "#92d8ff", "#97e4cb"]
LABELS = ["A   Direkt", "B   Kopie", "C   Live", "D   Snapshot"]
INK = "#e2ecf6"
BG = "#101923"


def duration(ns):
    if ns < 1000:
        return f"{ns:.0f} ns"
    return f"{ns / 1e6:.1f} ms".replace(".", ",")


def draw(rows, task, title):
    samples = [r for r in rows if r["seats"] == 1_000_000 and r["operation"] == task]
    step = math.ceil(max(r["q3_ns"] for r in rows if r["operation"] != "lookup") / 30e6) * 10
    limit = 3 * step
    fig, ax = plt.subplots(figsize=(6, 3.8), facecolor=BG)
    fig.subplots_adjust(left=0.06, right=0.94, bottom=0.13, top=0.81)
    fig.text(0.06, 0.89, title, color=INK, size=17, weight="bold")
    for pos, (row, color, label) in enumerate(zip(samples, COLORS, LABELS, strict=True)):
        y = 3 - pos
        med = row["median_ns"]
        ax.text(0, y + 0.24, label, color=color, weight="bold", size=14)
        ax.text(limit, y + 0.24, duration(med), ha="right", color=INK, size=14)
        ax.barh(y, limit, height=0.13, color="#253445")
        ax.barh(y, med / 1e6, height=0.13, color=color)
        ax.plot([row["q1_ns"] / 1e6, row["q3_ns"] / 1e6], [y, y], color=INK, lw=2)
    ax.set(xlim=(0, limit), ylim=(-0.24, 3.72), yticks=[], xticks=[0, step, 2 * step, limit])
    ax.spines[:].set_visible(False)
    ax.set_facecolor(BG)
    ax.tick_params(colors="#b4c5d8", labelsize=11, length=0)
    ax.set_xlabel("Millisekunden", color="#b4c5d8", fontsize=11)
    fig.savefig(OUT / f"{task}.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data = list(summarize())
    draw(data, "get", "Belegung abrufen")
    draw(data, "scan", "Alle Plätze durchlaufen")
