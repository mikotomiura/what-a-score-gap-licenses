"""Draw the figures of the manuscript from the records in data/raw/.

Run from the repository root:

    uv run --no-project --with matplotlib python analysis/figures/make_figures.py

Writes manuscript/figures/fig{1,2,3}.{pdf,png}. Every plotted value is read from data/raw/ with the
same paths as the ledger entries of Tables 2 and 5 (manuscript/numbers.toml), so the figures and the
tables come from the same records. Nothing is typed in by hand except labels.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "manuscript" / "figures"

# Reference categorical palette (dataviz skill, slots 1-3, validated on white). Text stays in the text inks.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "text.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
    }
)


def load(name: str) -> dict:
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def short(model: str) -> str:
    return model.replace("-q4_K_M", "")


def abbr(model: str) -> str:
    """The pair labels of Tables 2 and 5."""
    if model.startswith("qwen3:"):
        return short(model).removeprefix("qwen3:")
    return {"llama3.1:8b": "llama", "gemma2:9b": "gemma"}[model]


def save(fig: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------- Figure 1
def figure1() -> None:
    """The procedure: paired controls, the decision, and the two checks beside it."""
    fig, ax = plt.subplots(figsize=(7.9, 3.9))
    ax.set_xlim(0, 107)
    ax.set_ylim(0, 56)
    ax.axis("off")
    w = 32.5

    def box(x: float, y: float, h: float, head: str, body: str, edge: str = INK2) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.3,rounding_size=1.2",
                linewidth=1.1,
                edgecolor=edge,
                facecolor="white",
            )
        )
        ax.text(x + 1.5, y + h - 1.8, head, fontsize=8.0, fontweight="bold", va="top", ha="left")
        ax.text(x + 1.5, y + h - 6.6, body, fontsize=7.2, va="top", ha="left", color=INK, linespacing=1.4)

    def arrow(x0: float, y0: float, x1: float, y1: float) -> None:
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, linewidth=1.0, color=INK2))

    xs = (1.0, 37.5, 74.0)
    top, h1 = 30.0, 25.0
    box(
        xs[0],
        top,
        h1,
        "1  Paired controls",
        "Two arms show the same records\nand swap only the attribute that\nfixes the correct option.\nPer task we state which policies\nthat do not read it score zero.",
    )
    box(
        xs[1],
        top,
        h1,
        "2  Pre-registered decision",
        "Lower bound on the paired\ndifference of two models, with\nBonferroni over ordered pairs.\nNamed if the bound reaches the\nsmallest difference of interest.",
        edge=BLUE,
    )
    box(
        xs[2],
        top,
        h1,
        "3  Named pairs",
        "Score differences that meet\nthe registered rule. On their\nown they say nothing about\nreading the record.",
    )
    arrow(xs[0] + w + 0.6, top + h1 / 2, xs[1] - 0.6, top + h1 / 2)
    arrow(xs[1] + w + 0.6, top + h1 / 2, xs[2] - 0.6, top + h1 / 2)

    low, h2 = 1.0, 22.0
    box(
        xs[2],
        low,
        h2,
        "Check B: unit of analysis",
        "Does the bound still reach the\nsmallest difference when the\nunits of a replicate are pooled?",
        edge=AQUA,
    )
    box(
        xs[1],
        low,
        h2,
        "Check A: policy pairs",
        "Can a registered pair of policies\nthat do not read the attribute\nproduce a difference of the same\nsign above the smallest one?",
        edge=ORANGE,
    )
    box(
        xs[0],
        low,
        h2,
        "Reported with the decision",
        "A yes in check A: a score\ndifference only.\nCheck B: whether the difference\nholds over replicates.",
    )
    arrow(xs[2] + w / 2, top - 0.8, xs[2] + w / 2, low + h2 + 0.8)
    arrow(xs[2] + 3.0, top - 0.8, xs[1] + w - 3.0, low + h2 + 0.8)
    arrow(xs[1] - 0.6, low + h2 / 2, xs[0] + w + 0.6, low + h2 / 2)
    save(fig, "fig1")


# ---------------------------------------------------------------------------------------------- Figure 2
def figure2() -> None:
    """Experiment 1: the registered lower bound and the replicate-mean bound of each named pair."""
    d = load("exp1-verdict.json")
    sens = load("sensitivity.json")["experiment1_stage2"]
    dmin = d["delta_min"]
    rows = []  # (task, label, unit bound, replicate bound, policy pairs reproduce)
    for b in ("v2", "v3", "O_time"):
        bat = d["batteries"][b]
        for n, sn in zip(bat["named"], sens[b]["named"], strict=True):
            assert n["pair"] == sn["pair"]
            rep = (
                bat["replicate_lower_bounds"][" - ".join(n["pair"])]
                if "replicate_lower_bounds" in bat
                else sn["lower_bound_replicate"]
            )
            rows.append(
                (b, f"{abbr(n['pair'][0])} − {abbr(n['pair'][1])}", n["lower_bound"], rep, len(n["fixture_pairs"]) > 0)
            )
    assert len(rows) == 28

    fig, ax = plt.subplots(figsize=(6.6, 7.6))
    y, ticks, labels, seps = 0, [], [], []
    for task in ("v2", "v3", "O_time"):
        sub = [r for r in rows if r[0] == task]
        sub.sort(key=lambda r: r[2])
        for _, lab, unit, rep, fix in sub:
            col = ORANGE if fix else BLUE
            ax.plot([rep, unit], [y, y], color=GRID, linewidth=1.2, zorder=1)
            ax.scatter(unit, y, s=34, color=col, zorder=3, edgecolors="white", linewidths=1.0)
            ax.scatter(rep, y, s=34, facecolors="white", edgecolors=col, linewidths=1.5, zorder=3)
            both = (not fix) and rep >= dmin
            ticks.append(y)
            labels.append(f"{task}  {lab}" + ("  ◀ both checks" if both else ""))
            y += 1
        seps.append(y - 0.5)
        y += 0.8
    for s in seps[:-1]:
        ax.axhline(s + 0.4, color=GRID, linewidth=0.8)
    ax.axvline(dmin, color=INK, linewidth=1.0, linestyle=(0, (4, 3)))
    ax.axvline(0, color=INK2, linewidth=0.6)
    ax.text(dmin + 0.01, -0.9, "smallest difference of interest", fontsize=7.5, va="bottom", color=INK)
    ax.set_yticks(ticks, labels, fontsize=7.6)
    ax.set_ylim(y - 0.6, -2.0)
    ax.set_xlabel("Lower bound on the paired difference of $C$")
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    handles = [
        Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=6, label="no policy pair reproduces it"),
        Line2D([], [], marker="o", linestyle="", color=ORANGE, markersize=6, label="a policy pair reproduces it"),
        Line2D([], [], marker="o", linestyle="", color=INK2, markersize=6, label="registered bound (units)"),
        Line2D(
            [],
            [],
            marker="o",
            linestyle="",
            markerfacecolor="white",
            markeredgecolor=INK2,
            markersize=6,
            label="bound over replicate means",
        ),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=7.6)
    save(fig, "fig2")


# ---------------------------------------------------------------------------------------------- Figure 3
def figure3() -> None:
    """Experiment 2: the difference of each named pair in the aligned order, in the mean of both orders and anti-aligned."""
    e = load("exp2-verdict.json")
    sens = load("sensitivity.json")["experiment2_stage3"]["named"]
    dmin = load("exp1-verdict.json")["delta_min"]
    rows = []
    for p, sn in zip(e["established"], sens, strict=True):
        assert p == sn["pair"]
        rows.append((f"{abbr(p[0])} − {abbr(p[1])}", sn["diff_C_al"], sn["diff_T"], sn["diff_C_anti"]))
    assert len(rows) == 11
    rows.sort(key=lambda r: r[1] - r[2])

    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    for i, (lab, al, t, anti) in enumerate(rows):
        ax.plot([min(al, t, anti), max(al, t, anti)], [i, i], color=GRID, linewidth=1.2, zorder=1)
        ax.scatter(anti, i, s=34, marker="s", color=AQUA, edgecolors="white", linewidths=1.0, zorder=3)
        ax.scatter(t, i, s=40, marker="D", color=ORANGE, edgecolors="white", linewidths=1.0, zorder=3)
        ax.scatter(al, i, s=40, marker="o", color=BLUE, edgecolors="white", linewidths=1.0, zorder=3)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.8)
    ax.invert_yaxis()
    ax.set_xlabel("Difference of the pair in $C$ (first model minus second)")
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    handles = [
        Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=6, label="aligned order ($C_{al}$)"),
        Line2D([], [], marker="D", linestyle="", color=ORANGE, markersize=6, label="mean of both orders ($T$)"),
        Line2D([], [], marker="s", linestyle="", color=AQUA, markersize=6, label="anti-aligned order ($C_{anti}$)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, fontsize=7.6)
    # the decision is on the lower bound of the P difference (= C_al difference - T difference); the
    # point differences plotted here all exceed the smallest difference of interest
    assert all(al - t > dmin for _, al, t, _ in rows)
    save(fig, "fig3")


if __name__ == "__main__":
    figure1()
    figure2()
    figure3()
    print("wrote", ", ".join(sorted(p.name for p in OUT.glob("fig*"))))
