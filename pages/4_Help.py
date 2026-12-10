import streamlit as st

from pages.helper.chatbot import render_chatbot
from pages.helper.ui import apply_page_style

st.set_page_config(page_title="Help")
apply_page_style()

st.subheader("Using the system")
st.write(
	"Register a missing-person case with a clear photo, review case records, "
	"and use the matching page to check submitted sightings."
)

st.subheader("Need assistance?")
st.info("Contact your system administrator for account, data, or matching support.")

st.write("---")
render_chatbot("officer_help_chat")
