"""Generate a Pareto chart from the repository's live GitHub issue cat: labels."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def load_issues(repository: str) -> list[dict]:
    command = [
        "gh",
        "issue",
        "list",
        "--repo",
        repository,
        "--state",
        "all",
        "--limit",
        "200",
        "--json",
        "number,title,state,labels,url",
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def category_counts(issues: list[dict]) -> Counter:
    counts: Counter = Counter()
    for issue in issues:
        categories = [
            label["name"].removeprefix("cat: ")
            for label in issue["labels"]
            if label["name"].startswith("cat: ")
        ]
        if not categories:
            counts["uncategorized"] += 1
        else:
            counts.update(categories)
    return counts


def draw_pareto(counts: Counter, output: Path) -> None:
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    categories = [item[0] for item in ordered]
    values = [item[1] for item in ordered]
    total = sum(values)

    running = 0
    cumulative = []
    for value in values:
        running += value
        cumulative.append(running / total * 100)

    figure, count_axis = plt.subplots(figsize=(10, 6))
    bars = count_axis.bar(categories, values, color="#4f46e5", edgecolor="#312e81")
    count_axis.set_title("Pareto Analysis of GitHub Defects by Category")
    count_axis.set_xlabel("Issue category (`cat:` label)")
    count_axis.set_ylabel("Number of defects")
    count_axis.set_ylim(0, max(values) + 1.5)
    count_axis.grid(axis="y", alpha=0.25)
    count_axis.tick_params(axis="x", rotation=25)

    for bar, value in zip(bars, values):
        count_axis.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.08,
            str(value),
            ha="center",
            va="bottom",
            fontweight="bold",
        )

    percent_axis = count_axis.twinx()
    percent_axis.plot(
        categories,
        cumulative,
        color="#dc2626",
        marker="o",
        linewidth=2,
        label="Cumulative percentage",
    )
    percent_axis.set_ylabel("Cumulative percentage")
    percent_axis.set_ylim(0, 110)
    percent_axis.set_yticks(range(0, 101, 20))
    percent_axis.axhline(80, color="#dc2626", linestyle="--", alpha=0.35)
    for index, percentage in enumerate(cumulative):
        percent_axis.annotate(
            f"{percentage:.1f}%",
            (index, percentage),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            color="#991b1b",
            fontsize=9,
        )

    figure.text(
        0.01,
        0.01,
        f"Source: live GitHub issues, all states; n={total}",
        fontsize=9,
        color="#374151",
    )
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        default="momnakhan24/Online_leave_Management_system",
        help="GitHub owner/repository",
    )
    parser.add_argument("--output", type=Path, default=Path("evidence/pareto.png"))
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=Path("evidence/reports/issues_snapshot.json"),
    )
    args = parser.parse_args()

    issues = load_issues(args.repo)
    counts = category_counts(issues)

    args.snapshot.parent.mkdir(parents=True, exist_ok=True)
    args.snapshot.write_text(json.dumps(issues, indent=2) + "\n", encoding="utf-8")
    draw_pareto(counts, args.output)

    total = sum(counts.values())
    for category, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"{category}: {count} ({count / total * 100:.1f}%)")
    print(f"Total defects: {total}")
    print(f"Chart: {args.output}")
    print(f"Snapshot: {args.snapshot}")


if __name__ == "__main__":
    main()
