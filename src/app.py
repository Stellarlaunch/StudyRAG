import streamlit as st
from ask import answer, retrieve

st.set_page_config(page_title="StudyRAG", page_icon="📚", layout="centered")

EXAMPLES = [
    "What is the difference between a process and a thread?",
    "How does paging work, and what is a page table?",
    "What is a deadlock and how can it be prevented?",
    "Explain dynamic programming and how it differs from plain recursion.",
    "What is the difference between 3NF and BCNF?",
    "What does two-phase locking guarantee?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None

with st.sidebar:
    st.title("📚 StudyRAG")
    st.write(
        "An interview-prep assistant. Ask questions about operating systems, "
        "DSA, DBMS, and networking. Answers come only from retrieved chunks "
        "of the source PDFs and cite the file and page."
    )
    st.divider()
    st.subheader("Try an example")
    for ex in EXAMPLES:
        if st.button(ex, use_container_width=True):
            st.session_state.pending = ex
    st.divider()
    st.caption("Corpus: OSTEP chapters, Erickson DSA chapters, CMU DBMS notes, Beej's networking guide")
    st.caption("Search: all-MiniLM-L6-v2 + ChromaDB, 400-char chunks, top 5")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.title("StudyRAG")
st.caption("Ask an interview-prep question. Get an answer with file and page citations.")


def render_assistant(msg):
    st.markdown(msg["text"])
    st.caption(
        "Sources searched: "
        + ", ".join(f"{src} p.{p}" for src, p in msg["sources"])
    )
    with st.expander("Show retrieved chunks"):
        for doc, meta in msg["chunks"]:
            st.markdown(f"**{meta['source']}, page {meta['page']}**")
            st.text(doc)


if not st.session_state.messages:
    st.info("Pick an example from the sidebar or type your own question below.")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        if m["role"] == "user":
            st.markdown(m["text"])
        else:
            render_assistant(m)

typed = st.chat_input("Ask an OS, DSA, DBMS, or networking question...")
question = typed or st.session_state.pending
st.session_state.pending = None

if question:
    st.session_state.messages.append({"role": "user", "text": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching the corpus..."):
            try:
                text, sources = answer(question)
                chunks = retrieve(question)
                msg = {"role": "assistant", "text": text, "sources": sources, "chunks": chunks}
                render_assistant(msg)
                st.session_state.messages.append(msg)
            except Exception as e:
                st.error(
                    "Something went wrong while generating the answer. On the free "
                    "Gemini tier this is often a rate limit or overload, so wait a "
                    "minute and try again."
                )
                st.caption(str(e)[:200])