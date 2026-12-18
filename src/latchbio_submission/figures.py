"""Results figure in the style of LatchBio's benchmark papers, shown by app.py."""

import matplotlib
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle
from scipy.stats import t
from score import CAUSES

matplotlib.use("Agg")  # draw without opening windows, which a web server cannot do
import matplotlib.pyplot as plt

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


def draw(labels, correct, confidence):
    """Four panels: pass rate, confidence, pass rate by cause, and every result."""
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

        title(b, "B", "Confidence when right and when wrong", "One dot per answer; the line marks the average")
        for y, m in enumerate(models):
            for passed, lane, face, edge in ((True, y - 0.17, TEAL, "white"), (False, y + 0.17, "white", ORANGE)):
                values = confidence.loc[correct[m] == passed, m].dropna().sort_values()
                if values.empty:
                    continue
                # Equal values are stacked so that every answer stays visible.
                lift = values.groupby(values).cumcount() * 0.075
                b.scatter(values, lane - lift if passed else lane + lift, s=62, color=face, edgecolor=edge, linewidth=1.5, zorder=3)
                b.plot([values.mean()] * 2, [lane - 0.11, lane + 0.11], color=INK, linewidth=2, zorder=4)
                b.text(103, lane, f"{'right' if passed else 'wrong'} {values.mean():.0f}", va="center", fontsize=10, **MONO)
        b.set(xlim=(0, 100), ylim=(len(models) - 0.4, -0.6), xlabel="Model's stated confidence (0 to 100)")
        b.set_yticks(range(len(models)), models)
        b.grid(axis="x")
        mono_ticks(b, "x")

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
        plt.close(fig)  # frees memory; the figure can still be shown and saved
        return fig


def draw_choices(labels, given):
    """One small heatmap per model: correct cause against chosen cause. Zeros are left blank."""
    causes = list(CAUSES)
    short = ["Sensor", "Rhythm", "Blood flow", "ECG noise"]
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, len(given.columns), figsize=(14, 4), sharey=True, squeeze=False, gridspec_kw={"wspace": 0.08})
        for ax, model in zip(axes[0], given):
            counts = pd.crosstab(labels.cause, given[model]).reindex(index=causes, columns=causes, fill_value=0)
            ax.imshow(counts, cmap=HEAT, vmin=0, vmax=labels.cause.value_counts().max(), aspect="auto")
            for y in range(len(causes)):
                for x in range(len(causes)):
                    if counts.iloc[y, x]:
                        ax.text(x, y, counts.iloc[y, x], ha="center", va="center", fontsize=13, **MONO)
                ax.add_patch(Rectangle((y - 0.46, y - 0.46), 0.92, 0.92, fill=False, edgecolor=TEAL, linewidth=2))
            ax.set_title(model, fontsize=14, loc="left")
            ax.set_xticks(range(len(causes)), short)
            ax.set_yticks(range(len(causes)), short)
            ax.set_xlabel("Chosen cause")
            ax.set_xticks([x + 0.5 for x in range(len(causes) - 1)], minor=True)
            ax.set_yticks([y + 0.5 for y in range(len(causes) - 1)], minor=True)
            ax.grid(which="minor", color="white", linewidth=2)
            ax.spines[:].set_visible(False)
            ax.tick_params(which="both", length=0)
        axes[0][0].set_ylabel("Correct cause")
        plt.close(fig)  # frees memory; the figure can still be shown and saved
        return fig
