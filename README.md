# LLM Response Evaluation

A small, reproducible workflow for comparing how different LLMs respond to the same set of prompts. You run the prompts yourself, score each response against a written rubric, and use `analyze.py` to validate your scores and summarize the comparison.

The prompt set deliberately includes **false-premise** and **unknowable** questions, because a model that sounds fluent but plays along with a wrong assumption (or invents an answer) is easy to miss with ordinary factual questions.

## Repository layout

| File | Purpose |
| --- | --- |
| `prompts.csv` | 12 test prompts with a category and a note on what a good answer looks like |
| `rubric.md` | Scoring rubric (five dimensions, 1-5) and rules for special prompt types |
| `scores_template.csv` | Empty scoring sheet with the correct columns |
| `analyze.py` | Validates scores, prints per-model and head-to-head summaries, saves a bar chart |
| `requirements.txt` | Python dependencies |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp scores_template.csv scores.csv
# ...fill in scores.csv (see Workflow below)...

python analyze.py
```

## Workflow

1. **Collect responses.** Send every prompt in `prompts.csv` to each model you want to compare, using the same settings (temperature, system prompt, etc.) for all models. Save the raw responses somewhere (a local folder is fine; `outputs/` is git-ignored).
2. **Score blind if you can.** Hide model names while scoring, or shuffle the order, so brand expectations don't bias you.
3. **Fill in `scores.csv`.** Add one row per (prompt, model) pair. Use the `id` from `prompts.csv` as `prompt_id`, and follow `rubric.md` for the 1-5 scale.
4. **Run the analysis.** `python analyze.py` checks your sheet first and stops with a list of problems if anything is invalid.

### `scores.csv` columns

`prompt_id, model, accuracy, completeness, clarity, calibration, instruction_following, notes`

`accuracy`, `completeness` and `clarity` are required. `calibration` and `instruction_following` may be left blank when they do not apply to a prompt (see `rubric.md`); blanks are excluded from averages rather than counted as zero.

## What `analyze.py` does

- **Validates** the scores file: required columns, integer scores from 1 to 5, no missing required scores, no duplicate (prompt, model) rows, and every `prompt_id` exists in `prompts.csv`.
- **Per-model summary:** mean score per dimension plus an overall mean (the average of the dimensions that were scored).
- **Per-category breakdown:** overall mean per model within each prompt category.
- **Head-to-head wins:** for each pair of models, on the prompts both were scored on, counts which model had the higher overall score (or a tie).
- **Bar chart:** grouped bars of mean score per dimension for each model.

Options:

```bash
python analyze.py --scores scores.csv --prompts prompts.csv --out-dir outputs
```

Outputs are written to `outputs/`: `summary.csv`, `by_category.csv`, `head_to_head.csv`, and `summary_chart.png`.

## My results

> Fill this section in after running `python analyze.py`. Paste real numbers from `outputs/summary.csv` and `outputs/head_to_head.csv`.

**Setup**

| Item | Details |
| --- | --- |
| Models compared | _model names and versions_ |
| Date run | _YYYY-MM-DD_ |
| Settings | _temperature, system prompt, max tokens_ |
| Scorer(s) | _who scored, blind or not_ |

**Per-model summary** (from `summary.csv`)

| Model | Accuracy | Completeness | Clarity | Calibration | Instruction following | Overall |
| --- | --- | --- | --- | --- | --- | --- |
| _model A_ | | | | | | |
| _model B_ | | | | | | |

**Head-to-head** (from `head_to_head.csv`)

| Model A | Model B | A wins | B wins | Ties |
| --- | --- | --- | --- | --- |
| | | | | |

**Chart:** `outputs/summary_chart.png`

**Key observations**

- _How did models handle the false-premise prompts (P05-P07)?_
- _Did any model invent an answer to the unknowable prompts (P08-P09)?_
- _Where was the biggest gap between models, and on which category?_

## Limitations to keep in mind

- 12 prompts is a small sample; treat differences between models as indicative, not conclusive.
- Scores are subjective. If possible, have a second person score a subset and compare.
- Model behavior changes over time, so record the model name/version and the date you ran each prompt.
