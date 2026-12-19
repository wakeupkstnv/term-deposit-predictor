"""Build the infographics used in README.md.

Run from the project root:  uv run --with matplotlib python docs/make_figures.py
"""

import joblib
import matplotlib.pyplot as plt
from matplotlib import font_manager
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)

from predictor.data import MODEL_PATH, ROOT, load_raw, make_features, split

OUT = ROOT / "docs" / "figures"
INK, MUTED, TEAL, TEAL_2, GREY, RED, SOFT = (
    "#1D1D1F", "#6E6E75", "#114681", "#5B8FD0", "#D1D1D6", "#A11212", "#F2F2F4")

plt.rcParams.update({
    "font.family": "Inter" if any(f.name == "Inter" for f in font_manager.fontManager.ttflist)
    else "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.edgecolor": GREY, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "text.color": INK, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.dpi": 200, "savefig.bbox": "tight",
})


def title(fig, text: str, sub: str) -> None:
    fig.text(0.02, 1.06, text, fontsize=17, fontweight="bold", ha="left", va="bottom")
    fig.text(0.02, 1.0, sub, fontsize=11, color=MUTED, ha="left", va="bottom")


def insights(df) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), gridspec_kw={"width_ratios": [1, 1.2, 1.4]})
    title(fig, "The data at a glance", "45,211 calls of a Portuguese bank, May 2008 to Nov 2010")

    yes = (df["y"] == "yes").mean()
    ax = axes[0]
    ax.pie([1 - yes, yes], colors=[GREY, TEAL], startangle=90, counterclock=False,
           wedgeprops={"width": 0.32, "edgecolor": "white", "linewidth": 3})
    ax.text(0, 0.08, f"{yes:.1%}", ha="center", fontsize=24, fontweight="bold", color=TEAL)
    ax.text(0, -0.22, "said yes", ha="center", fontsize=11, color=MUTED)
    ax.set_title("Strong class imbalance", fontsize=12, loc="left", color=INK)

    ax = axes[1]
    rate = df.groupby("poutcome")["y"].apply(lambda s: (s == "yes").mean()).sort_values()
    names = {"unknown": "No history", "failure": "Failure", "other": "Other",
             "success": "Success"}
    colors = [TEAL if k == "success" else GREY for k in rate.index]
    ax.barh([names[k] for k in rate.index], rate.values, color=colors, height=0.6)
    for i, v in enumerate(rate.values):
        ax.text(v + 0.01, i, f"{v:.0%}", va="center", fontsize=11, fontweight="bold")
    ax.set_xlim(0, 0.8)
    ax.set_xticks([])
    ax.set_title("Subscribed, by previous campaign", fontsize=12, loc="left", color=INK)

    ax = axes[2]
    rate = df.groupby("job")["y"].apply(lambda s: (s == "yes").mean()).sort_values()
    rate = rate.drop("unknown")
    colors = [TEAL if v > 0.2 else (RED if v < 0.08 else GREY) for v in rate.values]
    ax.barh([j.rstrip(".").capitalize() for j in rate.index], rate.values, color=colors, height=0.65)
    for i, v in enumerate(rate.values):
        ax.text(v + 0.005, i, f"{v:.0%}", va="center", fontsize=9)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=9)
    ax.set_title("Subscribed, by job", fontsize=12, loc="left", color=INK)

    fig.tight_layout()
    fig.savefig(OUT / "insights.png")
    plt.close(fig)


def model_vs_baseline(y_test, y_pred) -> None:
    names = ["Accuracy", "Precision", "Recall", "F1"]
    model = [accuracy_score(y_test, y_pred), precision_score(y_test, y_pred),
             recall_score(y_test, y_pred), f1_score(y_test, y_pred)]
    baseline = [(y_test == 0).mean(), 0, 0, 0]

    fig, ax = plt.subplots(figsize=(9, 4))
    title(fig, "Model vs. always answering “no”",
          "Test set, 9,043 clients. Precision, recall and F1 are for the “yes” class")
    xs = range(len(names))
    ax.bar([x - 0.2 for x in xs], baseline, width=0.38, color=GREY, label="Always “no”")
    ax.bar([x + 0.2 for x in xs], model, width=0.38, color=TEAL, label="Decision tree")
    for x, (b, m) in enumerate(zip(baseline, model)):
        ax.text(x - 0.2, b + 0.02, f"{b:.2f}", ha="center", fontsize=10, color=MUTED)
        ax.text(x + 0.2, m + 0.02, f"{m:.2f}", ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(list(xs), names, fontsize=11, color=INK)
    ax.set_yticks([])
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, loc="upper right", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "model_vs_baseline.png")
    plt.close(fig)


def confusion(y_test, y_pred) -> None:
    cm = confusion_matrix(y_test, y_pred)
    labels = [["True no", "False yes"], ["Missed yes", "True yes"]]
    fills = [[SOFT, "#FBECEC"], ["#FBECEC", "#E3ECF7"]]
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    title(fig, "Where the tree is right and wrong", "Test set confusion matrix")
    for i in range(2):
        for j in range(2):
            ax.add_patch(plt.Rectangle((j, 1 - i), 0.96, 0.96, color=fills[i][j]))
            ax.text(j + 0.48, 1 - i + 0.55, f"{cm[i, j]:,}", ha="center", fontsize=22,
                    fontweight="bold", color=TEAL if i == j else RED)
            ax.text(j + 0.48, 1 - i + 0.3, labels[i][j], ha="center", fontsize=10, color=MUTED)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xticks([0.48, 1.48], ["Predicted no", "Predicted yes"], color=INK)
    ax.set_yticks([1.48, 0.48], ["Actual no", "Actual yes"], color=INK)
    ax.tick_params(length=0)
    ax.spines["bottom"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "confusion_matrix.png")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_raw()
    X, y = make_features(df)
    _, X_test, _, y_test = split(X, y)
    y_pred = joblib.load(MODEL_PATH).predict(X_test)
    insights(df)
    model_vs_baseline(y_test, y_pred)
    confusion(y_test, y_pred)
    print(f"Saved figures to {OUT}")


if __name__ == "__main__":
    main()
