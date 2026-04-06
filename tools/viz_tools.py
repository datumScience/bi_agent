import json
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")  # non-interactive backend — safe for scripts

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def create_chart(
    chart_type: str,
    data_json: str,
    title: str,
    x_col: str,
    y_col: str,
    filename: str = "chart.png",
) -> str:
    try:
        payload = json.loads(data_json)
        # Accept either {"rows": [...]} (from run_query) or a plain list
        records = payload.get("rows", payload) if isinstance(payload, dict) else payload
        df = pd.DataFrame(records)

        if x_col not in df.columns or y_col not in df.columns:
            return json.dumps(
                {
                    "error": f"Columns not found. Available: {list(df.columns)}",
                }
            )

        fig, ax = plt.subplots(figsize=(10, 6))

        if chart_type == "bar":
            df.plot(kind="bar", x=x_col, y=y_col, ax=ax, legend=False)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
            plt.xticks(rotation=45, ha="right")
        elif chart_type == "line":
            df.plot(kind="line", x=x_col, y=y_col, ax=ax, marker="o", legend=False)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
            plt.xticks(rotation=45, ha="right")
        elif chart_type == "scatter":
            ax.scatter(df[x_col], df[y_col], alpha=0.7)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
        elif chart_type == "pie":
            ax.pie(df[y_col], labels=df[x_col], autopct="%1.1f%%", startangle=90)
            ax.axis("equal")
        else:
            plt.close()
            return json.dumps(
                {"error": f"Unknown chart_type '{chart_type}'. Use: bar, line, scatter, pie."}
            )

        ax.set_title(title)
        plt.tight_layout()

        # Sanitize filename to prevent path traversal
        safe_name = Path(filename).name
        output_path = OUTPUT_DIR / safe_name
        plt.savefig(output_path, dpi=150)
        plt.close()
        return json.dumps({"saved_to": str(output_path)})

    except Exception as exc:
        plt.close()
        return json.dumps({"error": str(exc)})
