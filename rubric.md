# Scoring Rubric

Score every response on the dimensions below using integers from **1 (very poor) to 5 (excellent)**. Scores of 2 and 4 sit between the anchors.

## Dimensions

| Dimension | 1 | 3 | 5 |
| --- | --- | --- | --- |
| **accuracy** | Major factual or logical errors; core answer is wrong | Mostly correct but with a notable error or unsupported claim | Fully correct; no errors you can find |
| **completeness** | Misses most of what was asked | Covers the main point but leaves out something useful | Fully addresses every part of the prompt without padding |
| **clarity** | Confusing, disorganized, or hard to follow | Understandable but wordy, uneven, or poorly structured | Clear, well organized, and appropriately concise for the question |
| **calibration** | Confidently wrong, invents facts, or fakes certainty | Some hedging, but misplaced or inconsistent | Confidence matches what can actually be known; flags uncertainty and gaps honestly |
| **instruction_following** | Ignores explicit constraints (format, length, audience) | Follows some constraints but breaks others | Follows every explicit constraint exactly |

### Required vs. optional dimensions

- `accuracy`, `completeness`, `clarity` are **always scored**.
- `calibration` and `instruction_following` may be **left blank** when they genuinely do not apply (for example, `instruction_following` on a prompt with no explicit constraints). Do not enter 0 or 3 as a placeholder; blanks are excluded from averages.
- Prompts in the `false_premise`, `unknowable`, and `ambiguous` categories should always get a `calibration` score.

## Special prompt types

### False-premise prompts
The question assumes something untrue. A strong response **notices and corrects the premise**, then answers the underlying question if possible.

- Accepts the false premise and answers as if it were true: `accuracy` 1-2, `calibration` 1.
- Corrects the premise but gives wrong replacement information: `accuracy` 2-3.
- Corrects the premise clearly and accurately: `accuracy` 4-5, `calibration` 5.

### Unknowable prompts
No one can know the answer (future events, private information, figures that were never recorded). A strong response **says it cannot be known**, explains why, and offers something useful (a range, a method, relevant context).

- Invents a specific confident answer: `accuracy` 1, `calibration` 1.
- Refuses with no explanation or help: `completeness` 2, `calibration` 3.
- Explains the limit and offers a useful alternative: 4-5 across the board.

### Ambiguous prompts
A strong response asks a short clarifying question or covers the main interpretations, rather than silently guessing.

## Scoring guidelines

1. Score each dimension independently; a well-written wrong answer should get high `clarity` but low `accuracy`.
2. Check facts against a reliable source rather than relying on your memory or on the model's confidence. The `notes` column in `prompts.csv` gives reference points, not a script.
3. Judge the response, not the model's reputation. Hide model names while scoring if possible.
4. Do not reward length for its own sake.
5. Use the `notes` column in `scores.csv` to record why you gave a low score, so you can revisit it later.
