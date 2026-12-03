#!/usr/bin/env python3
"""Validate rubric scores and summarize an LLM response evaluation.

Reads a scores CSV (see scores_template.csv) and the prompts CSV, then:
  1. validates the scores,
  2. prints a per-model summary and a per-category breakdown,
  3. computes head-to-head wins between every pair of models,
  4. saves a grouped bar chart of mean score per dimension.

Usage:
    python analyze.py --scores scores.csv --prompts prompts.csv --out-dir outputs
"""
from __future__ import annotations

import argparse
import itertools
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

DIMENSIONS = ["accuracy", "completeness", "clarity", "calibration", "instruction_following"]
REQUIRED_DIMS = ["accuracy", "completeness", "clarity"]  # others may be blank (N/A)
ID_COLS = ["prompt_id", "model"]
MIN_SCORE, MAX_SCORE = 1, 5


def validate(raw: pd.DataFrame, prompt_ids: set[str]) -> tuple[pd.DataFrame, list[str]]:
    """Return (clean numeric dataframe, list of error messages)."""
    errors: list[str] = []

    missing_cols = [c for c in ID_COLS + DIMENSIONS if c not in raw.columns]
    if missing_cols:
        return raw, [f"Missing required column(s): {', '.join(missing_cols)}"]

    df = raw.copy()
    df[ID_COLS + DIMENSIONS] = df[ID_COLS + DIMENSIONS].apply(lambda c: c.str.strip())
    df["_line"] = df.index + 2  # CSV line number (header is line 1)
    df = df[~(df[ID_COLS + DIMENSIONS] == "").all(axis=1)]  # ignore fully blank rows

    for _, row in df.iterrows():
        line = row["_line"]
        if not row["prompt_id"]:
            errors.append(f"Line {line}: prompt_id is empty")
        elif row["prompt_id"] not in prompt_ids:
            errors.append(f"Line {line}: prompt_id '{row['prompt_id']}' not found in prompts file")
        if not row["model"]:
            errors.append(f"Line {line}: model is empty")

        for dim in DIMENSIONS:
            value = row[dim]
            if value == "":
                if dim in REQUIRED_DIMS:
                    errors.append(f"Line {line}: required score '{dim}' is blank")
                continue
            if not re.fullmatch(r"\d+", value):
                errors.append(f"Line {line}: '{dim}' must be an integer, got '{value}'")
            elif not MIN_SCORE <= int(value) <= MAX_SCORE:
                errors.append(
                    f"Line {line}: '{dim}' must be between {MIN_SCORE} and {MAX_SCORE}, got {value}"
                )

    dupes = df[df.duplicated(ID_COLS, keep=False) & (df["prompt_id"] != "") & (df["model"] != "")]
    for (pid, model), group in dupes.groupby(ID_COLS):
        lines = ", ".join(str(n) for n in group["_line"])
        errors.append(f"Duplicate rows for prompt '{pid}' and model '{model}' (lines {lines})")

    if errors:
        return df, errors

    for dim in DIMENSIONS:
        df[dim] = pd.to_numeric(df[dim].replace("", pd.NA), errors="coerce")
    df["overall"] = df[DIMENSIONS].mean(axis=1)  # mean of the dimensions that were scored
    return df.drop(columns="_line"), errors


def per_model_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby("model")[DIMENSIONS + ["overall"]].mean().round(2)
    summary.insert(0, "n_prompts", df.groupby("model")["prompt_id"].nunique())
    return summary.sort_values("overall", ascending=False)


def per_category_summary(df: pd.DataFrame, prompts: pd.DataFrame) -> pd.DataFrame | None:
    if "category" not in prompts.columns:
        return None
    merged = df.merge(prompts[["id", "category"]], left_on="prompt_id", right_on="id", how="left")
    table = merged.pivot_table(index="category", columns="model", values="overall", aggfunc="mean")
    return table.round(2)


def head_to_head(df: pd.DataFrame) -> pd.DataFrame:
    wide = df.pivot(index="prompt_id", columns="model", values="overall")
    rows = []
    for a, b in itertools.combinations(sorted(wide.columns), 2):
        shared = wide[[a, b]].dropna()
        diff = (shared[a] - shared[b]).round(6)
        rows.append(
            {
                "model_a": a,
                "model_b": b,
                "shared_prompts": len(shared),
                "a_wins": int((diff > 0).sum()),
                "b_wins": int((diff < 0).sum()),
                "ties": int((diff == 0).sum()),
            }
        )
    return pd.DataFrame(rows)


def save_chart(summary: pd.DataFrame, path: Path) -> None:
    data = summary[DIMENSIONS].T  # dimensions on x-axis, one bar series per model
    ax = data.plot(kind="bar", figsize=(10, 6), width=0.8)
    ax.set_ylim(0, MAX_SCORE)
    ax.set_ylabel(f"Mean score ({MIN_SCORE}-{MAX_SCORE})")
    ax.set_xlabel("Rubric dimension")
    ax.set_title("Mean rubric score by dimension")
    ax.set_xticklabels([d.replace("_", " ") for d in data.index], rotation=0)
    ax.legend(title="Model")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scores", default="scores.csv", help="scores CSV (default: scores.csv)")
    parser.add_argument("--prompts", default="prompts.csv", help="prompts CSV (default: prompts.csv)")
    parser.add_argument("--out-dir", default="outputs", help="output directory (default: outputs)")
    args = parser.parse_args()

    for label, p in (("Scores", args.scores), ("Prompts", args.prompts)):
        if not Path(p).is_file():
            print(f"{label} file not found: {p}", file=sys.stderr)
            if label == "Scores":
                print("Tip: cp scores_template.csv scores.csv, then fill it in.", file=sys.stderr)
            return 2

    prompts = pd.read_csv(args.prompts, dtype=str, keep_default_na=False)
    if "id" not in prompts.columns:
        print("Prompts file must have an 'id' column", file=sys.stderr)
        return 2
    raw = pd.read_csv(args.scores, dtype=str, keep_default_na=False)

    df, errors = validate(raw, set(prompts["id"]))
    if errors:
        print(f"Found {len(errors)} problem(s) in {args.scores}:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    if df.empty:
        print(f"No scored rows in {args.scores} yet. Fill it in and re-run.", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = per_model_summary(df)
    print("\n=== Per-model summary (mean scores) ===")
    print(summary.to_string())
    summary.to_csv(out_dir / "summary.csv")

    by_cat = per_category_summary(df, prompts)
    if by_cat is not None:
        print("\n=== Overall mean by prompt category ===")
        print(by_cat.to_string())
        by_cat.to_csv(out_dir / "by_category.csv")

    h2h = head_to_head(df)
    print("\n=== Head-to-head (higher overall score per prompt) ===")
    if h2h.empty:
        print("Need at least two models for head-to-head comparisons.")
    else:
        print(h2h.to_string(index=False))
        h2h.to_csv(out_dir / "head_to_head.csv", index=False)

    chart_path = out_dir / "summary_chart.png"
    save_chart(summary, chart_path)
    print(f"\nSaved results to {out_dir}/ (including {chart_path.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
