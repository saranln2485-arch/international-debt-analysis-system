import re
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPORT_PATH = BASE_DIR / "docs" / "EDA_REPORT.md"
DOCS_DIR = BASE_DIR / "docs"

IMAGE_PATTERN = re.compile(r"!\[([^\]]*)\]\((images/[^)]+)\)")


def render():
    st.header("Insights & EDA Report")

    if not REPORT_PATH.exists():
        st.warning("EDA report not found. Run `python scripts/eda.py` to generate it.")
        return

    text = REPORT_PATH.read_text(encoding="utf-8")

    # Render the report top-to-bottom, swapping markdown image refs for
    # st.image (Streamlit's markdown renderer won't load local file paths).
    pos = 0
    for match in IMAGE_PATTERN.finditer(text):
        chunk = text[pos:match.start()]
        if chunk.strip():
            st.markdown(chunk, unsafe_allow_html=False)
        image_path = DOCS_DIR / match.group(2)
        if image_path.exists():
            st.image(str(image_path), caption=match.group(1), use_container_width=True)
        pos = match.end()
    remainder = text[pos:]
    if remainder.strip():
        st.markdown(remainder, unsafe_allow_html=False)
