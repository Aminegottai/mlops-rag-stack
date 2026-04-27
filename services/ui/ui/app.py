import os
import httpx
import streamlit as st

API_BASE = os.environ.get("API_BASE_URL", "http://localhost:8080")

st.set_page_config(page_title="RAG Groq", layout="wide")
st.title("RAG (Groq + Kafka + Chroma)")

tab1, tab2 = st.tabs(["Upload", "Chat"])

with tab1:
    st.subheader("Upload document (PDF/DOCX)")
    f = st.file_uploader("Choose a file", type=["pdf", "docx"])
    if st.button("Upload") and f is not None:
        files = {"file": (f.name, f.getvalue())}
        r = httpx.post(f"{API_BASE}/documents", files=files, timeout=60)
        st.write(r.json())

with tab2:
    st.subheader("Ask a question")
    q = st.text_area("Question", height=100)
    top_k = st.slider("Top K", 2, 12, 6)
    if st.button("Ask") and q.strip():
        r = httpx.post(f"{API_BASE}/chat", json={"question": q, "top_k": top_k}, timeout=120)
        data = r.json()
        st.markdown("### Answer")
        st.write(data["answer"])
        st.markdown("### Sources")
        st.json(data["sources"])