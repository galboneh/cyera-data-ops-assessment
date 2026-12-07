"""Send every text in a data file to an OpenAI model with a given prompt, and save the answers.

Usage (from the project folder):
    py src/run_prompts.py <prompt file> <data file> <output file>

Example:
    py src/run_prompts.py sample_prompt.txt data/test.csv results/test_old_prompt.csv

Needs the environment variable OPENAI_API_KEY (see README).
If the run stops in the middle, run the same command again:
rows that already have an answer are skipped.
"""
import os
import sys
import time

import pandas as pd
from openai import OpenAI

MODEL = "gpt-4.1-mini"        # to be confirmed once the account exists
LABELS = ["Email", "SSN", "Credit Card", "Phone Number", "Name", "Address", "Tax ID", "None"]


def clean_answer(answer):
    """Turn the model's reply into one of the 8 labels, if possible."""
    answer = answer.strip().strip(".").strip()
    for label in LABELS:
        if answer.lower() == label.lower():
            return label
    return answer               # not a valid label: keep it as is, so it shows up as an error


def classify(client, prompt, text):
    """Ask the model for one text. If the request fails, wait and try again."""
    for attempt in range(5):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt + "\n\nText: " + text}],
                temperature=0,      # same input -> same answer
            )
            return clean_answer(response.choices[0].message.content or "")
        except Exception as error:
            print(f"  error ({type(error).__name__}), waiting 20 seconds and retrying...")
            time.sleep(20)
    return "ERROR"


def main():
    prompt_file, data_file, output_file = sys.argv[1], sys.argv[2], sys.argv[3]

    client = OpenAI()           # reads the key from the OPENAI_API_KEY environment variable
    prompt = open(prompt_file, encoding="utf-8").read()
    data = pd.read_csv(data_file, keep_default_na=False)

    # Continue from where a previous run stopped
    if os.path.exists(output_file):
        done = pd.read_csv(output_file, keep_default_na=False)
        answers = dict(zip(done["text_sample"], done["model_label"]))
    else:
        answers = {}

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    for i, text in enumerate(data["text_sample"], start=1):
        if text in answers and answers[text] != "ERROR":
            continue
        answers[text] = classify(client, prompt, text)
        print(f"{i}/{len(data)}  {text!r} -> {answers[text]}")

        # Save after every answer, so nothing is lost if the run stops
        data["model_label"] = data["text_sample"].map(answers).fillna("")
        data[data["model_label"] != ""].to_csv(output_file, index=False)

    print("done:", output_file)


if __name__ == "__main__":
    main()
