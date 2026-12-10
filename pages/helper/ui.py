import streamlit as st


APP_STYLES = """
<style>
:root {
    --ink: #17324d;
    --muted: #536777;
    --accent: #0b7285;
    --accent-dark: #075766;
    --tech: #1b9aaa;
    --warning: #d98e04;
    --line: #d6e1e8;
    --surface: #ffffff;
}
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #eaf1f5 0%, #f7fafb 52%, #e3edf2 100%);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: #17324d; }
[data-testid="stSidebar"] * { color: #f4f8fa; }
[data-testid="stSidebar"] a {
    border-radius: 8px;
    margin: 0.15rem 0.6rem;
    padding: 0.35rem 0.6rem;
}
[data-testid="stSidebar"] a:hover,
[data-testid="stSidebar"] a[aria-current="page"] {
    background: var(--accent);
    color: #ffffff;
}
[data-testid="stMainBlockContainer"] {
    max-width: 1120px;
    padding-top: 2.25rem;
    padding-bottom: 3rem;
}
h1, h2, h3, label, p, [data-testid="stMarkdownContainer"] {
    color: var(--ink);
}
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid var(--line);
    border-left: 4px solid var(--accent);
    border-radius: 10px;
    padding: 1rem 1.1rem;
}
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { color: var(--ink); }
div[data-testid="stIFrame"] {
    background: #ffffff;
    border: 2px solid #9ccbd1;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(23, 50, 77, 0.12);
    overflow: hidden;
    padding: 0.3rem;
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input,
div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    border: 1px solid var(--line);
    border-radius: 9px;
    background: var(--surface);
    color: var(--ink);
}
div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus,
div[data-testid="stNumberInput"] input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(11, 114, 133, 0.14);
}
div[data-testid="stFileUploader"] section {
    background: rgba(255, 255, 255, 0.94);
    border: 1.5px dashed #86aeb8;
    border-radius: 14px;
}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] * {
    color: var(--muted) !important;
}
div[data-testid="stRadio"] {
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 0.35rem 0.85rem 0.55rem;
}
div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] p,
div[data-testid="stCheckbox"] label {
    color: var(--ink) !important;
}
div[data-testid="stButton"] button,
div[data-testid="stForm"] button[type="submit"],
div[data-testid="stForm"] button,
button[kind="primary"],
button[kind="primaryFormSubmit"] {
    background: #d9f1f4 !important;
    border: 1px solid #8fcbd2 !important;
    border-radius: 9px !important;
    color: var(--ink) !important;
    font-weight: 700 !important;
}
div[data-testid="stButton"] button:hover,
div[data-testid="stForm"] button[type="submit"]:hover,
div[data-testid="stForm"] button:hover,
button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover {
    background: #b8e3e8 !important;
    border-color: var(--accent) !important;
    color: var(--ink) !important;
}
.section-title {
    border-left: 4px solid var(--tech);
    color: var(--ink);
    font-size: 1.35rem;
    font-weight: 750;
    margin: 1.25rem 0 0.65rem;
    padding-left: 0.75rem;
}
.map-legend {
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid var(--line);
    border-radius: 8px;
    color: var(--muted);
    font-size: 0.85rem;
    margin-top: 0.75rem;
    padding: 0.65rem 0.85rem;
}
@media (max-width: 700px) {
    [data-testid="stMainBlockContainer"] { padding: 1.35rem 1rem 2rem; }
}
</style>
"""


def apply_page_style(title=None, description=None) -> None:
    """Apply the shared application theme."""
    st.markdown(APP_STYLES, unsafe_allow_html=True)
