# Data Operations Analyst: Technical Assessment

Error analysis and improvement of a PII classification prompt.

## Where to find each part

Nothing needs to be run to read the work. The four required items:

| Required item | Where |
|---|---|
| **1. Your analysis** (code, metrics, visualizations, insights) | `notebooks/01_error_analysis.ipynb`: errors of the current system (Part 1)<br>`notebooks/02_prompt_evaluation.ipynb`: evaluation of the new prompt (Part 2) |
| **2. Improved prompt**: the rewritten version | `prompts/improved_prompt.txt` (the original is `sample_prompt.txt`) |
| **2. Improved prompt**: evidence that it works better | `notebooks/02_prompt_evaluation.ipynb`: before/after on dev and test, precision and recall, manual review. Short version below in "Results in short" |
| **3. Summary document** (findings, recommendations, validation) | `SUMMARY.md` (one page) |
| **4. README** (how to run, assumptions) | this file: "How to run" and "Assumptions" below. Use of AI is at the end |

Suggested reading order: `SUMMARY.md`, then notebook 01, then notebook 02.

GitHub shows the notebooks with all their outputs and charts, so they can be read without running them.

## Results in short

I don't know which model produced the original results in `classification_results.csv`. So to compare the prompts fairly, I ran **both** the old and the new prompt myself, on the same model (`gpt-4.1-mini`) and on all 569 unique texts. The only thing that changes between the two runs is the prompt. (The old prompt's results here differ from the original file, most likely because the model is different; see notebook 02, section 7.)

| | Old prompt (re-run on gpt-4.1-mini) | New prompt | New prompt + code rules |
|---|---|---|---|
| Errors (out of 569) | 37 | 7 | **3** (all are label issues) |
| Email precision | 0.81 | 1.00 | **1.00** |
| None recall | 0.79 | 1.00 | **1.00** |
| Test set errors (out of 171) | 10 | 0 | **0** |

## Folder structure

```
README.md                      this file
SUMMARY.md                     Part 3, the one-page summary

notebooks/
  01_error_analysis.ipynb      Part 1
  02_prompt_evaluation.ipynb   Part 2

prompts/improved_prompt.txt    the new prompt
sample_prompt.txt              the original prompt
classification_results.csv     the original data

src/
  split_data.py                splits the data into dev (70%) and test (30%)
  run_prompts.py               sends each text to the model with a prompt and saves the answers
  rules.py                     format rules that run after the model (digit counts, dash positions)

data/                          dev.csv and test.csv, the split
results/                       the model's answers: old and new prompt, on dev and on test
```

## How to run

Python 3.9 or later. Install the packages:

```
pip install pandas matplotlib scikit-learn jupyter openai
```

(`openai` is only needed to re-run the prompts.)

**The notebooks** read the saved results, so they run without an API key and at no cost. Open them in Jupyter or VS Code from the `notebooks` folder and run all cells.

**Re-running the whole process** (optional). From the project folder:

```
py src/split_data.py
py src/run_prompts.py sample_prompt.txt           data/dev.csv  results/dev_old_prompt.csv
py src/run_prompts.py prompts/improved_prompt.txt data/dev.csv  results/dev_new_prompt.csv
py src/run_prompts.py sample_prompt.txt           data/test.csv results/test_old_prompt.csv
py src/run_prompts.py prompts/improved_prompt.txt data/test.csv results/test_new_prompt.csv
```

`run_prompts.py` needs an OpenAI API key in the environment variable `OPENAI_API_KEY`. If it stops in the middle, run the same command again and it continues from where it stopped. (On macOS/Linux, use `python` instead of `py`.)

## Assumptions

**Main assumption:** the new prompt and the code rules are built from the formats in this file: US formats (phone numbers from other countries appear only with a `+` country code), values with dashes, and short texts with nothing around them. They are not guaranteed to work on other data, such as local phone numbers from other countries written without a `+` (for example an Israeli `03-1234567`), other countries' tax IDs, numbers without dashes, or values inside sentences. Supporting new data would mean checking its formats, extending the prompt and rules, and evaluating again.

1. **The labels are the ground truth** for all the metrics. Labels I think are wrong (`98-7654321`, `1234567890`, `-5244`) are reported separately and not changed.
2. **Phone numbers:** a number without a `+` country code is a US number, and a complete one has 10 digits. 7-digit numbers like `555-1234` are None, because that is how the data is labelled.
3. **SSN vs. Tax ID:** told apart by the dash position, as in the labels: 3-2-4 is SSN (even if it starts with 9), 2-7 is Tax ID. A 9-digit number without dashes is SSN, the more sensitive option. "Tax ID" in this data means EIN.
4. **Credit cards:** 13 to 19 digits. I did not add a Luhn check, because only 19 of the 58 labelled cards pass it.
5. **Text with more than one kind of PII:** the answer is the most sensitive one, in this order: SSN, Credit Card, Tax ID, Email, Phone Number, Address, Name. This order is my own judgement and should be confirmed with the product team.
6. **One label per text**, as in the data.
7. **Same model for both prompts:** I don't know which model produced the original file, so I ran the old prompt again on `gpt-4.1-mini` and compared both prompts on it.
8. **Duplicates:** some texts appear twice. I kept one copy of each before splitting (582 rows -> 569), so the same text can't be in both dev and test.
9. **Confidence scores** are not used in the fix. They look generated, so a threshold set on this file may not work on real data (see the summary).

## How I used AI

I used Claude (Anthropic) as an assistant throughout this assignment: to help write and debug the Python code, to discuss the error patterns I found and the decisions about the prompt and the rules, and to review my wording. I read the misclassified examples myself, and the conclusions and decisions are my own.

I also used Gemini (Google) as a second opinion, to question my decisions. I did not take its answers as given: I challenged them with my own questions before deciding.

The prompts were evaluated with OpenAI's `gpt-4.1-mini` through its API.
