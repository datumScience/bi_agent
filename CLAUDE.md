# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
pip install -r requirements.txt
```

Requires an `ANTHROPIC_API_KEY` in a `.env` file (loaded via `python-dotenv`).

## Running

```bash
# Web UI (Streamlit)
streamlit run app.py

# Interactive REPL
python main.py

# Single question via CLI argument
python main.py "What was total revenue by region last quarter?"
```

## Architecture

This is a tool-calling BI agent that answers natural-language questions about CSV data.

**Request flow:**
1. `main.py` — CLI entry point; calls `agent.ask(question)`
2. `agent.py` — Core agent loop using `anthropic.beta.messages.tool_runner`. Wraps tools with `@beta_tool` decorator and streams tool calls until the model produces a final text response. Uses `claude-haiku-4-5`.
3. `tools/data_tools.py` — DuckDB-backed data layer. All CSVs in `data/` are auto-registered as SQL views by filename stem (e.g. `data/sales.csv` → `SELECT ... FROM sales`). Each new connection re-registers all views.
4. `tools/viz_tools.py` — Matplotlib chart renderer. Saves PNGs to `outputs/` using the non-interactive `Agg` backend.

**Adding data:** Drop any `.csv` file into `data/` — it becomes immediately queryable without code changes.

**Adding tools:** Define a new function in `tools/`, decorate it with `@beta_tool` in `agent.py`, and append it to the `TOOLS` list.

**Query result cap:** `run_query` truncates results to 200 rows before returning to the model.
