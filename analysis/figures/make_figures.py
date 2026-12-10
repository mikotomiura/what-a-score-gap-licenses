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
    """The procedure and the ladder of what a named score gap licenses, with the counts of Experiment 1."""
    ph = load("posthoc.json")["delta_min_sweep"]["0.10"]
    s1, s2 = ph["steps_experiment1"], ph["steps_experiment2"]
    fig, ax = plt.subplots(figsize=(7.9, 3.9))
    ax.set_xlim(0, 107)
    ax.set_ylim(0, 54)
    ax.axis("off")

    def box(x: float, y: float, w: float, h: float, head: str, body: str, edge: str = INK2) -> None:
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
        ax.text(x + 1.4, y + h - 1.6, head, fontsize=7.9, fontweight="bold", va="top", ha="left")
        ax.text(x + 1.4, y + h - 5.9, body, fontsize=7.0, va="top", ha="left", color=INK, linespacing=1.35)

    def arrow(x0: float, y0: float, x1: float, y1: float) -> None:
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, linewidth=1.0, color=INK2))

    # top: how a named pair is produced
    w0, top, h0 = 49.0, 38.0, 15.0
    box(
        1.0,
        top,
        w0,
        h0,
        "Paired controls",
        "Two arms swap the attribute that fixes the correct\noption, so the correct label swaps. Per task we\nstate which policies that do not read it score zero.",
    )
    box(
        57.0,
        top,
        w0,
        h0,
        "Pre-registered decision",
        "Lower bound on the paired difference of two models;\nBonferroni over ordered pairs. A pair is named when the\nbound reaches the smallest difference of interest.",
        edge=BLUE,
    )
    arrow(1.0 + w0 + 0.6, top + h0 / 2, 57.0 - 0.6, top + h0 / 2)

    # bottom: the ladder
    w, h, y = 24.0, 23.0, 1.0
    xs = (1.0, 27.7, 54.4, 81.1)
    steps = [
        ("1  Named", f"Score difference\n(registered rule).\n\nExperiment 1: {s1['named']}\nExperiment 2: {s2['named']}", BLUE),
        (
            "2  No policy pair",
            f"Per task: no registered\npair of policies produces\nthe same sign above the\nsmallest difference.\nExp. 1: {s1['no_policy_pair']}   Exp. 2: {s2['no_policy_pair']}",
            ORANGE,
        ),
        (
            "3  Worst case",
            f"Still named when answers\nnaming neither option take\nworst values (registered).\n$r$: share of the target.\nExp. 1: {s1['worst_case']}",
            AQUA,
        ),
        (
            "4  Replicate means",
            f"Bound over replicate\nmeans also reaches it\n(description; limited by\nthe interval and $R$).\nExp. 1: {s1['replicate']}",
            INK2,
        ),
    ]
    for x, (head, body, edge) in zip(xs, steps, strict=True):
        box(x, y, w, h, head, body, edge=edge)
    for x0, x1 in zip(xs[:-1], xs[1:], strict=True):
        arrow(x0 + w + 0.5, y + h / 2, x1 - 0.5, y + h / 2)
    # elbow from the decision down to step 1
    ex, ey = 57.0 + w0 / 2, 31.5
    ax.plot([ex, ex, xs[0] + w / 2], [top - 0.8, ey, ey], color=INK2, linewidth=1.0)
    arrow(xs[0] + w / 2, ey, xs[0] + w / 2, y + h + 0.9)
    ax.text(
        xs[1], ey - 3.6, "What a named pair licenses: each step keeps the pairs that pass it", fontsize=7.6, color=INK2
    )
    save(fig, "fig1")


# ---------------------------------------------------------------------------------------------- Figure 2
def figure2() -> None:
    """Experiment 1: the step each named pair reaches, with its registered and replicate-mean bounds."""
    d = load("exp1-verdict.json")
    sens = load("sensitivity.json")["experiment1_stage2"]
    ceil = load("posthoc.json")["replicate_ceiling"]["experiment1"]
    dmin = d["delta_min"]
    rows = []  # (task, label, unit bound, replicate bound, ceiling, step reached)
    for b in ("v2", "v3", "O_time"):
        bat = d["batteries"][b]
        for n, sn, cn in zip(bat["named"], sens[b]["named"], ceil[b]["named"], strict=True):
            assert n["pair"] == sn["pair"] == cn["pair"]
            rep = (
                bat["replicate_lower_bounds"][" - ".join(n["pair"])]
                if "replicate_lower_bounds" in bat
                else sn["lower_bound_replicate"]
            )
            step = 1 if n["fixture_pairs"] else (3 if n["sensitivity_ok"] else 2)
            if step == 3 and rep >= dmin:
                step = 4
            rows.append(
                (
                    b,
                    f"{abbr(n['pair'][0])} − {abbr(n['pair'][1])}",
                    n["lower_bound"],
                    rep,
                    cn["replicate_lower_bound_if_constant"],
                    step,
                )
            )
    assert len(rows) == 28
    colour = {1: ORANGE, 2: BLUE, 3: AQUA, 4: INK}

    fig, ax = plt.subplots(figsize=(6.6, 7.8))
    y, ticks, labels, seps = 0, [], [], []
    for task in ("v2", "v3", "O_time"):
        sub = [r for r in rows if r[0] == task]
        sub.sort(key=lambda r: r[2])
        for _, lab, unit, rep, cl, step in sub:
            col = colour[step]
            ax.plot([rep, unit], [y, y], color=GRID, linewidth=1.2, zorder=1)
            ax.scatter(unit, y, s=34, color=col, zorder=3, edgecolors="white", linewidths=1.0)
            ax.scatter(rep, y, s=34, facecolors="white", edgecolors=col, linewidths=1.5, zorder=3)
            ax.scatter(cl, y, s=22, marker="|", color=INK, linewidths=1.2, zorder=4)
            ticks.append(y)
            labels.append(f"{task}  {lab}  (step {step})")
            y += 1
        seps.append(y - 0.5)
        y += 0.8
    for s_ in seps[:-1]:
        ax.axhline(s_ + 0.4, color=GRID, linewidth=0.8)
    ax.axvline(dmin, color=INK, linewidth=1.0, linestyle=(0, (4, 3)))
    ax.axvline(0, color=INK2, linewidth=0.6)
    ax.text(dmin + 0.01, -0.9, "smallest difference of interest", fontsize=7.5, va="bottom", color=INK)
    ax.set_yticks(ticks, labels, fontsize=7.4)
    ax.set_ylim(y - 0.6, -2.0)
    ax.set_xlabel("Lower bound on the paired difference of $C$")
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    handles = [
        Line2D([], [], marker="o", linestyle="", color=ORANGE, markersize=6, label="stops at step 1 (a policy pair produces it)"),
        Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=6, label="stops at step 2"),
        Line2D([], [], marker="o", linestyle="", color=AQUA, markersize=6, label="reaches step 3"),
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
        Line2D([], [], marker="|", linestyle="", color=INK, markersize=7, label="its ceiling (no spread)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=7.3)
    assert sum(r[5] == 3 for r in rows) == load("posthoc.json")["delta_min_sweep"]["0.10"]["steps_experiment1"]["worst_case"]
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
