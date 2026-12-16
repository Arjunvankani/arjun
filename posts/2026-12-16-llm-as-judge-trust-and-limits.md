---
title: "LLM-as-judge: where I trust it and where I don't"
date: 2026-12-16
tags: [evals]
summary: "Using a model to grade a model is useful and risky. Here's the line I draw."
---

Once you have more test cases than you can read, using an LLM to grade outputs is tempting. I use it. I just don't trust it everywhere.

## Where it works well

- **Checking for a specific fact.** "Does this answer state that refunds take 5 to 7 days?" is a narrow question that models answer reliably.
- **Comparing two answers** for the same question, especially on clarity or completeness. Pairwise is easier than absolute scoring.
- **Format and policy checks.** Did the answer include a citation? Did it avoid giving financial advice? Is it in the requested language?

## Where I don't rely on it

- **Correctness of numbers.** If the answer is a number, compute the correct number and compare. Don't ask a model whether 4,832 looks right.
- **Its own family's outputs**, without checking. Judges tend to prefer answers that sound like themselves.
- **Vague scales.** "Rate helpfulness from 1 to 10" produces numbers that drift and cluster. Use yes/no questions with clear criteria.
- **Anything high-stakes** without human spot checks.

## How I keep it honest

1. Write the judge's criteria as specific yes/no questions.
2. Hand-grade 30 to 50 examples myself.
3. Run the judge on the same examples and measure how often it agrees with me.
4. Only use it at scale once agreement is high, and re-check whenever I change the judge prompt or model.

An LLM judge is a measuring instrument. Like any instrument, calibrate it before you believe it.
