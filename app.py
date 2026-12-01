import base64                              # turns the cloud picture into text the page can use
import os
import sys
sys.path.insert(0, "src")

import streamlit as st                     # the web page toolkit

if "GEMINI_API_KEY" in st.secrets:         # on Streamlit Cloud the key lives in secrets, not in environment variables
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

from answer import answer                  # our Gemini answer step
from index import search, build_index      # our ChromaDB search step

if not os.path.exists("chroma_db"):        # the search index is not in GitHub, so build it on first start
    build_index("data/product_brief.pdf")

@st.cache_data(show_spinner=False)         # remember results so repeat questions cost no Gemini call
def get_answer(q):
    return answer(q), search(q)

# Black buttons with white text for the suggestion row
button_css = """<style>
div[data-testid="stHorizontalBlock"] button {
    background-color: #000000;
    color: #FFFFFF;
    border: none;
}
div[data-testid="stHorizontalBlock"] button p {
    color: #FFFFFF;
}
</style>"""
st.markdown(button_css, unsafe_allow_html=True)

# Cloud picture behind the whole page, if the file is there
if os.path.exists("assets/clouds.jpg"):
    with open("assets/clouds.jpg", "rb") as f:
        encoded = base64.b64encode(f.read()).decode()   # the picture as text
    background_css = f"""<style>
    .stApp {{
        background-image: url("data:image/jpeg;base64,{encoded}");
        background-size: cover;
        background-attachment: fixed;
    }}
    </style>"""
    st.markdown(background_css, unsafe_allow_html=True)

st.title("AI Product Brief Copilot")
st.caption("Ask a question about the Northfold Lumen Denim Jacket brief.")

# The stock flat lay photo, if the file is there
if os.path.exists("assets/flat_lay.jpg"):
    st.image("assets/flat_lay.jpg", width=300, caption="Stock photo from Pexels")

if "history" not in st.session_state:      # create the notepad once per browser tab
    st.session_state.history = []

SUGGESTIONS = [
    "How much does the jacket cost?",
    "What material is it made of?",
    "How do I wash it?",
    "When does it launch?",
]

st.write("Try a question:")
cols = st.columns(len(SUGGESTIONS))
clicked = None
for col, text in zip(cols, SUGGESTIONS):   # one button per suggestion
    if col.button(text):
        clicked = text

question = st.text_input("Or type your own question", placeholder="e.g. Does it come in blue?")
if st.button("Ask") and question:
    clicked = question

if clicked:
    with st.spinner("Reading the brief..."):
        try:
            reply, sources = get_answer(clicked)
            st.session_state.history.append((clicked, reply, sources))
        except Exception:
            st.error("The model did not respond. Try again in a moment.")

for q, reply, sources in reversed(st.session_state.history):  # newest first
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        st.write(reply)
        with st.expander("Sources"):
            for hit in sources:
                st.markdown(f"**Page {hit['page']}**")
                st.caption(hit["text"])