# PII Classifier: Findings and Recommendations

## Key findings

**1. The system raises too many false alarms.** 80 of 582 results are wrong (86% accuracy), and 78 of the 80 are texts with no PII that were flagged as PII. Real PII is almost never missed. Email is the worst case: only half of the "Email" alerts are real emails (precision 0.49).

**2. The model reacts to surface signs and does not check if the value is complete.** Almost every error is one of four patterns:

- `sales@`: an `@` with no domain, called Email (36 errors)
- `info@company`: a domain with no `.com`, called Email (22)
- `555-1234`: 7 digits with no area code, called Phone Number (16)
- `john.doe`, `admin`: no `@` at all, called Email (3)

**3. The cause is the prompt.** It describes what PII *usually* looks like ("Emails usually have @", "Phone numbers have digits"), never defines None, and has no examples of text that looks like PII but is not.

**4. Some labels are wrong or inconsistent.** `98-7654321` is labelled SSN but has the Tax ID format, `1234567890` has 10 digits but is labelled SSN in one row and None in another, `-5244` (4 digits) is labelled Phone while `555-1234` (7 digits) is labelled None, and only 19 of 58 card numbers pass the Luhn check that every real card passes. Wrong labels make a correct model look wrong.

**5. Confidence scores already separate errors from correct answers.** Every error has a confidence of 0.79 or less, while 87% of the correct PII answers are 0.84 or more. The system does not use this today.

## What I changed, and the result

- **A new prompt** with clear rules for what makes each value complete, a definition of None, and examples of near-misses.
- **4 simple code rules after the model.** On the dev set, the new prompt still made 4 real errors, and all of them were about counting digits or reading dash positions (for example, `123-456-7890` has 10 digits but was called SSN). Code does this reliably, so the rules check the format after the model (3-2-4 digits = SSN, 10 digits = Phone Number).

I don't know which model produced the original results, so I ran both the old and the new prompt myself on the same model (`gpt-4.1-mini`), on all 569 unique texts:

| | Old prompt (re-run on gpt-4.1-mini) | New prompt + rules |
|---|---|---|
| Errors | 37 | **3** (all are label issues) |
| Email precision | 0.81 | **1.00** |
| None recall (non-PII texts recognised) | 0.79 | **1.00** |
| Test set (171 rows not used for any fix) | 10 errors | **0 errors** |

## Recommendations

1. **Adopt the new prompt together with the code rules, after checking them on real data.** The prompt handles meaning, and the rules handle digit counts and formats.
2. **Fix the labels and write labelling guidelines** for the unclear cases: short phone numbers, 10-digit numbers, SSNs that start with 9 (real SSNs never do), and card numbers that fail Luhn.
3. **Send low-confidence PII answers to review.** Set the threshold on real data, not on this file, since the scores here look generated.
4. **Extend the rules for real data:** a Luhn check for cards, real SSN rules (no 000, 666 or 9xx), and per-country phone formats (for example, Israeli numbers have 9 digits).
5. **Decide on the Tax ID category.** Here it means EIN (a business). An ITIN looks like an SSN and identifies a person, so it may need its own category or the SSN level of sensitivity.

## How I would validate the improvements

1. **A hard test set** of new examples that are not in this file: numbers without dashes, other countries' formats, values inside sentences, and names of companies and places.
2. **A labelled sample of real production data**, since this file is synthetic and simple: IDs are US-only (SSN, EIN), phone numbers without a `+` are all 10-digit US-style numbers, and every value is short, formatted and on its own.
3. **Precision and recall per category, not only accuracy.** Accuracy hid the Email problem behind good results in other categories.
4. **Re-run the same evaluation on every prompt or model change, on the same model**, and check that no category gets worse.

**Limitations:** I read all the errors in Part 1 before writing the prompt, and the data is easy and repetitive, so these results need to be confirmed on new data.
