---
name: add-dataset
description: Add a CSV file to the BI agent. Profiles the data, copies it into data/, and suggests questions to ask.
---

The user wants to add a CSV dataset to this BI agent. The file path is: $ARGUMENTS

Do the following steps in order:

1. **Validate** the file exists and is a .csv file. If not, stop and tell the user.

2. **Profile the data** using Python/DuckDB:
   - Row count and column count
   - Column names and inferred types
   - Null/missing value counts per column
   - Sample 5 rows

3. **Copy the file** into the `data/` directory of this repo (the working directory). Use the original filename. If a file with that name already exists, ask the user before overwriting.

4. **Summarize** for the user:
   - What the dataset contains
   - Any data quality issues noticed (high null rates, mixed types, etc.)
   - 3–5 example natural language questions this dataset would be good for answering

Keep the summary concise and actionable.
