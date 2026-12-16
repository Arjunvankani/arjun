---
title: "The most underrated prompt in text-to-SQL is your schema description"
date: 2026-12-16
tags: [sql-agent, production]
summary: "Column names like amt_2 and flg_act are why your SQL agent is wrong. Plain-English descriptions fix more than model upgrades."
---

When a text-to-SQL agent returns the wrong number, the instinct is to blame the model or rewrite the system prompt. In my experience the culprit is usually the schema itself.

Real databases are full of names like `amt_2`, `flg_act`, `status` with seven undocumented values, and three tables that all look like "campaigns". A human analyst learns these quirks over months. The model sees them cold, every time.

## What I add for every table and column

- **What it is in plain English.** "`spend`: money spent on ads in INR, including tax."
- **Allowed values** for status-like columns, and what each means.
- **Units and time zones.** "Timestamps are UTC; users talk in IST."
- **Gotchas.** "Deleted campaigns stay in this table with `is_deleted = true`; exclude them unless asked."
- **Which table to prefer** when several overlap. "Use `daily_campaign_stats` for performance questions, not the raw `events` table."

## Expose views, not tables

I give the agent a small set of reporting views with clean names and pre-joined data, instead of the raw schema. Fewer joins means fewer wrong joins, and the views double as documentation.

## Add examples

A handful of question-and-SQL pairs for the trickiest concepts (active user, churn, conversion) teaches the model your business definitions better than any paragraph.

## Treat it as code

Schema descriptions live in the repo, get reviewed, and run against the golden question set whenever they change. When someone adds a column, the description is part of the same pull request.

A better model writes better SQL. A better schema description makes every model write better SQL.
