---
title: "Structured outputs: validate, repair once, then fail honestly"
date: 2026-12-16
tags: [llm, production]
summary: "When an LLM must return JSON, the model is only half the solution. Validation and a clear failure path are the other half."
---

Agents constantly need structured data from models: a route decision, extracted fields, a SQL query, parameters for a tool. Modern APIs offer structured output modes that make valid JSON far more reliable. They don't remove the need for checks.

## Valid JSON isn't correct data

A response can match your schema perfectly and still be wrong: a date in the wrong year, an ID that doesn't exist, an enum value that's technically allowed but contradicts another field. Schema compliance is the floor, not the ceiling.

## My three-step pattern

**1. Validate.** Parse into a typed model (Pydantic, for example) and add business rules: dates in range, IDs that exist, fields consistent with each other.

**2. Repair once.** If validation fails, send the model its output and the exact error: "`end_date` is before `start_date`". One retry fixes most problems.

**3. Fail honestly.** If the repair also fails, don't loop forever and don't pass bad data downstream. Return a clear error, log it, and show the user a useful message.

## Tips

- **Keep schemas small.** Big nested schemas fail more. Split into steps if needed.
- **Use enums** for categories instead of free text.
- **Include a "none of these" option** so the model isn't forced to pick a wrong category.
- **Describe fields** in the schema: units, formats, examples.
- **Log failures.** They show which fields confuse the model.

Structured output modes made JSON reliable. Your validation makes the data trustworthy.
