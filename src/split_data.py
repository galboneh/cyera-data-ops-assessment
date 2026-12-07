"""Split classification_results.csv into a dev set (70%) and a test set (30%).

dev  = the rows I look at while improving the prompt.
test = rows I do NOT look at while improving; used only at the end to check the result.

Run from the project folder:  py src/split_data.py
"""
import pandas as pd
from sklearn.model_selection import train_test_split

# keep_default_na=False: otherwise pandas reads the label "None" as an empty value.
df = pd.read_csv("classification_results.csv", keep_default_na=False)

# Some texts appear twice. Keep one copy of each, so the same text
# can't end up in both dev and test.
df = df.drop_duplicates(subset="text_sample", keep="first")

# stratify: keep the same share of each label in both sets.
# random_state: makes the split identical every time the script runs.
dev, test = train_test_split(df, test_size=0.3, stratify=df["true_label"], random_state=42)

dev.to_csv("data/dev.csv", index=False)
test.to_csv("data/test.csv", index=False)

print(f"dev: {len(dev)} rows, test: {len(test)} rows")
print(pd.DataFrame({"dev": dev["true_label"].value_counts(), "test": test["true_label"].value_counts()}))
