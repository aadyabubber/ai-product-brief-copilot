import base64                              # turns the picture into text the page can use
import os
import sys
sys.path.insert(0, "src")

import streamlit as st                     # the web page toolkit

if not os.path.exists(".env"):             # on your laptop the .env file holds the key, so skip secrets
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]   # on Streamlit Cloud, read it from secrets

from answer import answer                  # our Gemini answer step
from index import search, build_index, collection     # our ChromaDB search step

if collection.count() == 0:                # build the index when it is empty, not when the folder is missing
    build_index("data/product_brief.pdf")

@st.cache_data(show_spinner=False)         # remember results so repeat questions cost no Gemini call
def get_answer(q):
    return answer(q), search(q)

# Black buttons with white text, wrapping long labels
button_css = """<style>
div[data-testid="stHorizontalBlock"] button {
    background-color: #000000;
    border: none;
}
div[data-testid="stHorizontalBlock"] button p {
    color: #FFFFFF;
    white-space: normal;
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
st.write(
    "This is a prototype that answers questions about one sample product brief, "
    "a fictional denim jacket called the Northfold Lumen. It answers only from that brief. "
    "Anything outside it gets \"I don't know.\""
)

with st.expander("How it works"):
    st.write(
        "1. The brief's PDF is split into short sections.\n"
        "2. Each section is turned into numbers that capture its meaning.\n"
        "3. Your question is matched to the most similar sections.\n"
        "4. Gemini writes an answer using only those sections, and the page numbers are shown as sources."
    )

# The stock flat lay photo, if the file is there
if os.path.exists("assets/flat_lay.jpg"):
    st.image("assets/flat_lay.jpg", width=300, caption="Stock photo from Pexels")

if "history" not in st.session_state:      # create the notepad once per browser tab
    st.session_state.history = []

# Every question the brief can answer, grouped by topic
GROUPS = {
    "Price and delivery": [
        "How much does the jacket cost?",
        "Is shipping free on a $120 order?",
        "How long does standard delivery take?",
    ],
    "Returns": [
        "What is the return policy?",
        "How long do refunds take?",
        "Can I return a worn jacket?",
    ],
    "Materials and care": [
        "What material is the jacket made of?",
        "How should I wash the jacket?",
        "Can I tumble dry it?",
    ],
    "Fit and launch": [
        "What sizes are available?",
        "Does the jacket run large or small?",
        "When does the jacket launch?",
    ],
}

st.subheader("Questions you can ask")
clicked = None
for group, questions in GROUPS.items():
    st.markdown(f"**{group}**")
    cols = st.columns(3)
    for i, text in enumerate(questions):   # one button per question, filling its column
        if cols[i % 3].button(text, key=text, use_container_width=True):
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