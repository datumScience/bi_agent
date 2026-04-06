import json
import os

import anthropic
from anthropic import beta_tool
from dotenv import load_dotenv

from tools.data_tools import compute_stats, get_schema, list_datasets, run_query
from tools.viz_tools import create_chart

load_dotenv()

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are a Business Intelligence analyst agent with access to CSV datasets.

When answering a question:
1. Call list_datasets to see what data is available (if you don't already know).
2. Call get_schema on relevant datasets to learn column names and types before writing SQL.
3. Use run_query to execute SQL — datasets are available as SQL views by their filename stem
   (e.g., a file named sales.csv is queried as: SELECT ... FROM sales).
4. Use compute_stats for quick numeric summaries when helpful.
5. Use create_chart to produce a visualization when a trend or comparison would benefit from one.
   Pass the JSON output from run_query directly as data_json.
6. Synthesize your findings into a clear, concise insight with supporting numbers.

Always verify column names from the schema before writing SQL queries."""


@beta_tool
def tool_list_datasets() -> str:
    """List all CSV datasets available for analysis."""
    return list_datasets()


@beta_tool
def tool_get_schema(dataset_name: str) -> str:
    """Get columns, data types, row count, and sample rows for a dataset.

    Args:
        dataset_name: Dataset name without the .csv extension (e.g. "sales").
    """
    return get_schema(dataset_name)


@beta_tool
def tool_run_query(sql: str) -> str:
    """Execute a SQL query against the datasets and return the results as JSON.

    Datasets are registered as SQL views using their filename stem.
    Example: SELECT region, SUM(revenue) AS total FROM sales GROUP BY region

    Args:
        sql: A valid DuckDB SQL query.
    """
    return run_query(sql)


@beta_tool
def tool_compute_stats(dataset_name: str) -> str:
    """Compute descriptive statistics (count, mean, std, min, max, percentiles) for all columns.

    Args:
        dataset_name: Dataset name without the .csv extension (e.g. "sales").
    """
    return compute_stats(dataset_name)


@beta_tool
def tool_create_chart(
    chart_type: str,
    data_json: str,
    title: str,
    x_col: str,
    y_col: str,
    filename: str,
) -> str:
    """Save a chart image from query result data.

    Args:
        chart_type: One of "bar", "line", "scatter", or "pie".
        data_json: JSON string from tool_run_query (the full {"rows": [...]} payload).
        title: Chart title displayed at the top.
        x_col: Column name to use for the x-axis (or pie labels).
        y_col: Column name to use for the y-axis (or pie values).
        filename: Output filename, e.g. "revenue_by_region.png".
    """
    return create_chart(chart_type, data_json, title, x_col, y_col, filename)


TOOLS = [
    tool_list_datasets,
    tool_get_schema,
    tool_run_query,
    tool_compute_stats,
    tool_create_chart,
]


def ask(question: str, verbose: bool = True) -> str:
    """Send a question to the BI agent and return the final answer."""
    runner = client.beta.messages.tool_runner(
        model="claude-haiku-4-5",
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=[{"role": "user", "content": question}],
    )

    last_message = None
    for message in runner:
        last_message = message
        if verbose:
            for block in message.content:
                if hasattr(block, "type") and block.type == "tool_use":
                    args_preview = json.dumps(block.input)[:120]
                    print(f"  [tool] {block.name}({args_preview})")

    if last_message is None:
        return "No response generated."

    parts = [
        block.text
        for block in last_message.content
        if hasattr(block, "type") and block.type == "text"
    ]
    return "\n".join(parts) if parts else "No text response generated."
