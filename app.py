import streamlit as st
from rag import ask, TOP_K
st.set_page_config(page_title="Date Palm Assistant")
st.title("Date Palm Assistant")
st.caption("answers only from 4 documents about the date palm")
# history of the session (like in TP2)
if "history" not in st.session_state:
    st.session_state.history = []
with st.sidebar:
    st.header("Options")
    k = st.slider("Top-k", 1, 8, TOP_K)
    diagnostic = st.checkbox("Diagnostic mode (show the chunks)")
    if st.button("Clear history"):
        st.session_state.history = []
def show_answer(h):
    st.write(h["answer"])
    if h["sources"]:
        st.caption("Sources : " + ", ".join(h["sources"]))
    if diagnostic:
        with st.expander("Retrieved chunks"):
            for c in h["chunks"]:
                st.markdown(f"**{c['source']}** | page {c['page']} | score {c['score']}")
                st.write(c["text"])
# show the old messages
for h in st.session_state.history:
    with st.chat_message("user"):
        st.write(h["question"])
    with st.chat_message("assistant"):
        show_answer(h)
question = st.chat_input("Ask a question about the date palm")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("searching in the documents..."):
            result = ask(question, k)
        h = {"question": question, "answer": result["answer"],
             "sources": result["sources"], "chunks": result["chunks"]}
        show_answer(h)
    st.session_state.history.append(h)