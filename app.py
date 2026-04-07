import contextlib
import io
import json
from pathlib import Path

import streamlit as st

from agent import ask
from tools.data_tools import get_schema

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="BI Agent", page_icon="📊", layout="wide")
st.title("📊 BI Agent")
st.caption("Ask questions about your CSV data in plain English.")

# ── Sidebar: CSV upload ──────────────────────────────────────────────────────
with st.sidebar:
    st.header("Datasets")
    uploaded = st.file_uploader("Upload a CSV", type="csv", accept_multiple_files=True)
    if uploaded:
        for f in uploaded:
            dest = DATA_DIR / f.name
            dest.write_bytes(f.read())
            st.success(f"Saved {f.name}")

    csvs = list(DATA_DIR.glob("*.csv"))
    if csvs:
        st.markdown("**Available datasets:**")
        for p in csvs:
            st.markdown(f"- `{p.stem}`")
    else:
        st.info("No datasets yet. Upload a CSV above.")

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab_chat, tab_data = st.tabs(["Chat", "Datasets"])

# ── Dataset explorer ──────────────────────────────────────────────────────────
with tab_data:
    csvs = list(DATA_DIR.glob("*.csv"))
    if not csvs:
        st.info("No datasets yet. Upload a CSV in the sidebar.")
    else:
        selected = st.selectbox("Select a dataset", [p.stem for p in csvs])
        if selected:
            raw = get_schema(selected)
            schema = json.loads(raw)
            if "error" in schema:
                st.error(schema["error"])
            else:
                col1, col2 = st.columns(2)
                col1.metric("Rows", f"{schema['row_count']:,}")
                col2.metric("Columns", len(schema["columns"]))

                st.subheader("Schema")
                st.table(schema["columns"])

                st.subheader("Sample rows")
                st.dataframe(schema["sample_rows"], use_container_width=True)

# ── Chat ─────────────────────────────────────────────────────────────────────
with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            for img in msg.get("images", []):
                if Path(img).exists():
                    st.image(img)

    question = st.chat_input("Ask a question about your data…")

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            tool_placeholder = st.empty()
            answer_placeholder = st.empty()

            tool_lines: list[str] = []
            existing_outputs = set(OUTPUT_DIR.glob("*.png"))

            # Capture stdout tool-call logs from agent.ask()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                answer = ask(question, verbose=True)

            for line in buf.getvalue().splitlines():
                if line.strip():
                    tool_lines.append(line.strip())

            if tool_lines:
                with tool_placeholder.expander("Tool calls", expanded=False):
                    for line in tool_lines:
                        st.code(line, language=None)

            answer_placeholder.markdown(answer)

            # Display any charts produced during this turn
            new_outputs = sorted(
                set(OUTPUT_DIR.glob("*.png")) - existing_outputs,
                key=lambda p: p.stat().st_mtime,
            )
            for img_path in new_outputs:
                st.image(str(img_path), caption=img_path.name)

        images = [str(p) for p in new_outputs]
        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "images": images}
        )
