"""Summarize Stroop task CSV files and save a table and two figures."""

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save figures without opening plot windows.
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
TABLE_DIR = PROJECT_DIR / "results" / "tables"
FIGURE_DIR = PROJECT_DIR / "results" / "figures"
MINIMUM_RT = 0.2  # Exclude anticipatory responses under 200 ms.


def load_trials():
    trials = []
    for path in DATA_DIR.glob("*.csv"):
        with path.open(newline="", encoding="utf-8") as data_file:
            for row in csv.DictReader(data_file):
                # Practice trials, misses, and incorrect responses are not analyzed.
                if row["block"] != "main" or row["missed"] == "1" or row["correct"] != "1":
                    continue
                try:
                    rt = float(row["rt_s"])
                except (TypeError, ValueError):
                    continue
                if rt >= MINIMUM_RT:
                    trials.append({"participant_id": row["participant_id"],
                                   "condition": row["condition"], "rt_s": rt})

    # Remove unusually slow responses within each person's condition (above 3 SD).
    kept = []
    groups = {}
    for row in trials:
        groups.setdefault((row["participant_id"], row["condition"]), []).append(row)
    for group in groups.values():
        mean_rt = sum(row["rt_s"] for row in group) / len(group)
        variance = sum((row["rt_s"] - mean_rt) ** 2 for row in group) / max(1, len(group) - 1)
        sd_rt = math.sqrt(variance)
        kept.extend(row for row in group if sd_rt == 0 or row["rt_s"] <= mean_rt + 3 * sd_rt)
    return kept


def main():
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    trials = load_trials()
    if not trials:
        print("No analyzable trials found. Run the task first and try again.")
        return

    participant_means = {}
    for row in trials:
        participant_means.setdefault((row["participant_id"], row["condition"]), []).append(row["rt_s"])

    summary = []
    for condition in ("congruent", "incongruent"):
        values = [sum(rts) / len(rts) for (participant, cond), rts in participant_means.items()
                  if cond == condition]
        if not values:
            continue
        mean_rt = sum(values) / len(values)
        variance = sum((value - mean_rt) ** 2 for value in values) / max(1, len(values) - 1)
        sd_rt = math.sqrt(variance)
        summary.append({"condition": condition, "mean_rt_s": mean_rt, "sd_rt_s": sd_rt,
                        "se_rt_s": sd_rt / math.sqrt(len(values)), "n_participants": len(values)})

    with (TABLE_DIR / "stroop_summary.csv").open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=summary[0].keys())
        writer.writeheader()
        writer.writerows(summary)

    # Mean reaction time by condition with each participant's mean shown as a dot.
    fig, ax = plt.subplots(figsize=(6, 4))
    conditions = [row["condition"] for row in summary]
    means = [row["mean_rt_s"] for row in summary]
    errors = [row["se_rt_s"] for row in summary]
    ax.bar(conditions, means, yerr=errors, color=["#4c9f70", "#d88455"], capsize=5)
    for index, condition in enumerate(conditions):
        values = [sum(rts) / len(rts) for (participant, cond), rts in participant_means.items()
                  if cond == condition]
        ax.scatter([index] * len(values), values, color="#30343b", zorder=3, label="Participant mean"
                   if index == 0 else None)
    ax.set(title="Stroop reaction time by condition", xlabel="Condition",
           ylabel="Mean reaction time (seconds)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "reaction_time_by_condition.png", dpi=200)
    plt.close(fig)

    # Distribution of correct-trial reaction times after cleaning.
    fig, ax = plt.subplots(figsize=(6, 4))
    for condition, color in (("congruent", "#4c9f70"), ("incongruent", "#d88455")):
        values = [row["rt_s"] for row in trials if row["condition"] == condition]
        if values:
            ax.hist(values, bins=15, alpha=0.65, color=color, label=condition)
    ax.set(title="Correct-trial reaction time distribution", xlabel="Reaction time (seconds)",
           ylabel="Number of trials")
    ax.legend(title="Condition", frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "reaction_time_distribution.png", dpi=200)
    plt.close(fig)
    print(f"Saved the summary table and figures under {PROJECT_DIR / 'results'}")


if __name__ == "__main__":
    main()
