"""Simple format rules that run AFTER the model and can override its answer.

Why: language models don't count digits reliably. On the dev set the model
called "123-456-7890" (10 digits) an SSN, and called "567-89-0123" (an SSN
format) None. Counting digits and checking dash positions is something code
always gets right.

The rules only look at texts made of digits and separators. For any other
text the model's answer is kept.
"""
import re


def apply_rules(text, model_label):
    text = text.strip()

    # SSN format: 3-2-4 digits, e.g. 321-54-9876
    if re.fullmatch(r"\d{3}-\d{2}-\d{4}", text):
        return "SSN"

    # Tax ID format: 2-7 digits, e.g. 47-1234567
    if re.fullmatch(r"\d{2}-\d{7}", text):
        return "Tax ID"

    # Only digits and separators (spaces, dashes, dots, brackets): count the digits
    if re.fullmatch(r"[\d\s\-.()]+", text):
        digits = sum(ch.isdigit() for ch in text)
        if digits == 10:
            return "Phone Number"
        if 13 <= digits <= 19:
            return "Credit Card"

    # Otherwise keep the model's answer
    return model_label
