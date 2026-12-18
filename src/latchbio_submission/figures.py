"""Results figure in the style of LatchBio's benchmark papers, shown by app.py."""

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
from scipy.stats import t
from score import CAUSES

ORANGE, TEAL, INK, MUTED, GRID = "#c87941", "#2a9d8f", "#1a1a1a", "#6b6b6b", "#d9d5c9"
HEAT = LinearSegmentedColormap.from_list("heat", ["#f7ede4", ORANGE])
MONO = {"family": ["JetBrains Mono", "DejaVu Sans Mono"]}
STYLE = {"font.family": ["Liberation Serif", "DejaVu Serif"], "font.size": 12, "text.color": INK, "axes.labelcolor": INK,
         "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#a8a08f", "axes.axisbelow": True,
         "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": INK}


def title(ax, letter, text, subtitle):
    ax.annotate(f"{letter}.", (0, 1), (0, 24), xycoords="axes fraction", textcoords="offset points", color=ORANGE, fontsize=14)
    ax.annotate(text, (0, 1), (20, 24), xycoords="axes fraction", textcoords="offset points", fontsize=14)
    ax.annotate(subtitle, (0, 1), (20, 9), xycoords="axes fraction", textcoords="offset points", fontsize=10.5, color=MUTED)


def mono_ticks(ax, axis):
    for label in getattr(ax, f"get_{axis}ticklabels")():
        label.set(**MONO, fontsize=10)


def draw(labels, correct):
    n = len(labels)
    correct = correct[correct.mean().sort_values(ascending=False, kind="stable").index]
    models = list(correct)
    by_cause = correct.groupby(labels.cause).mean() * 100
    names = [CAUSES[c][0].upper() + CAUSES[c][1:] for c in by_cause.index]

    with plt.rc_context(STYLE):
        fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(15, 8.4), gridspec_kw={"hspace": 0.62, "wspace": 0.5, "width_ratios": [1.15, 1]})

        title(a, "A", "Benchmark pass rate", f"{n} questions, one attempt each; bars show 95% CI")
        rate, half = correct.mean() * 100, correct.astype(float).sem() * t.ppf(0.975, n - 1) * 100
        a.barh(models, rate, height=0.5, color=ORANGE)
        a.errorbar(rate, models, xerr=[half.clip(upper=rate), half.clip(upper=100 - rate)], fmt="none", ecolor=MUTED, capsize=3, linewidth=1.2)
        for y, m in enumerate(models):
            a.text(104, y, f"{rate[m]:.1f}%  {correct[m].sum()}/{n}", va="center", fontsize=10, bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": GRID}, **MONO)
        chance = 100 * labels.cause.value_counts(normalize=True).max()
        a.axvline(chance, color=INK, linestyle=(0, (3, 3)), linewidth=1)
        a.text(chance + 1, -0.46, f"same answer every time: {chance:.0f}%", fontsize=10, color=MUTED, va="center")
        a.set(xlim=(0, 100), ylim=(len(models) - 0.4, -0.65), xlabel="Pass rate (%)")
        a.grid(axis="x")
        mono_ticks(a, "x")

        title(b, "B", "Pass rate by cause", f"Mean of {len(models)} models, {n // len(by_cause)} questions per cause")
        mean = by_cause.mean(axis=1)
        b.bar([name.replace(" ", "\n", 1) for name in names], mean, width=0.55, color=TEAL)
        for x, v in enumerate(mean):
            b.text(x, v + 2, f"{v:.1f}", ha="center", fontsize=10, **MONO)
        b.set(ylim=(0, 100), ylabel="Mean pass rate (%)")
        b.grid(axis="y")
        mono_ticks(b, "y")

        title(c, "C", "Pass rate by model and cause", "Percent of questions passed")
        c.imshow(by_cause.T, cmap=HEAT, vmin=0, vmax=100, aspect="auto")
        for y, m in enumerate(models):
            for x, v in enumerate(by_cause[m]):
                c.text(x, y, f"{v:.0f}", ha="center", va="center", fontsize=12, **MONO)
        c.set_xticks(range(len(names)), names)
        c.set_yticks(range(len(models)), models)
        c.set_xticks([x + 0.5 for x in range(len(names) - 1)], minor=True)
        c.set_yticks([y + 0.5 for y in range(len(models) - 1)], minor=True)
        c.grid(which="minor", color="white", linewidth=2)

        title(d, "D", "Result for every question", "Filled = passed, outline = failed")
        x, centres = 0, []
        for cause in by_cause.index:
            ids = labels.index[labels.cause == cause]
            centres.append(x + (len(ids) - 1) / 2)
            for i in ids:
                for y, m in enumerate(models):
                    style = {"fc": TEAL, "ec": TEAL} if correct.loc[i, m] else {"fc": "white", "ec": "#a8a08f"}
                    d.add_patch(FancyBboxPatch((x - 0.3, y - 0.22), 0.6, 0.44, boxstyle="round,pad=0,rounding_size=0.12", linewidth=1.2, **style))
                d.text(x, len(models) - 0.45, i, ha="center", va="center", fontsize=9, color=MUTED, **MONO)
                x += 1
            x += 0.6
        for centre, name in zip(centres, names):
            d.text(centre, -0.5, name.replace(" ", "\n", 1), ha="center", va="center", fontsize=11)
        d.set(xlim=(-0.6, x - 1), ylim=(len(models) - 0.25, -0.7), xticks=[])
        d.set_yticks(range(len(models)), models)
        for ax in (c, d):
            ax.spines[:].set_visible(False)
            ax.tick_params(which="both", length=0)
        return fig
