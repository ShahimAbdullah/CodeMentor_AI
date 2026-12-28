"""CodeMentor AI: Streamlit programming question-answering assistant."""
from pathlib import Path
import pandas as pd
import streamlit as st
from data_loader import demo_files, load_documents
from rag_engine import RAGAssistant, Settings, LLM_MODEL, EMBEDDING_MODEL, CONTEXT_LIMIT
from evaluation import run_evaluation, summarize
from explainer import explain, MAX_CHARS
from dashboard import dashboard_html
from study_notes import study_notes

BASE = Path(__file__).resolve().parent
st.set_page_config(page_title="CodeMentor AI", page_icon="⚡", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1250px; padding-top: 2.1rem; padding-bottom: 3rem;}
[data-testid="stSidebar"] {border-right:1px solid #303654;}
[data-testid="stSidebar"] h1 {font-size:1.5rem; color:#76efd7;}
[data-testid="stMetric"] {background:#171b31; padding:15px 18px; border:1px solid #303654; border-radius:12px;}
[data-testid="stMetricValue"] {font-size:1.8rem; font-weight:700;}
[data-testid="stChatMessage"] {background:#171b31; border:1px solid #303654; border-radius:14px; padding:13px;}
.hero {background:linear-gradient(110deg,#302B70,#5C56BD); color:white; padding:25px 29px; border-radius:15px; margin-bottom:24px;}
.hero h1 {color:white; margin:0; padding:0; font-size:2rem; line-height:1.2;}
.hero p {color:#E6E4FF; margin:8px 0 0; font-size:1rem;}
.hero {background:radial-gradient(circle at 95% 0%,#15616e,transparent 50%),linear-gradient(110deg,#151a42,#49349c);}
.hero .eyebrow {color:#8cf4dd; font-weight:700; font-size:.8rem; letter-spacing:.13em; margin:0 0 8px;}
@media(max-width:640px) {
    .hero {padding:18px;}
    .hero h1 {font-size:1.55rem;}
    [data-testid="stChatMessage"] {padding:8px;}
}
</style>
""", unsafe_allow_html=True)

def index_files(files):
    with st.spinner("Reading documents and creating semantic embeddings…"):
        chunks, errors = load_documents(files)
        if not chunks:
            st.error("No text could be indexed.")
            for e in errors:
                st.warning(e)
            return False
        try:
            engine = RAGAssistant(chunks)
        except Exception as exc:
            st.error(f"Could not load embedding model: {exc}")
            return False
        st.session_state.engine = engine
        st.session_state.files = files
        st.session_state.messages = []
        st.session_state.errors = errors
        return True

def show_result(result):
    st.markdown(result.answer)
    if result.refused:
        st.warning(result.verification)
    else:
        st.caption(f"Evidence check: {result.verification}")
    c1, c2, c3 = st.columns(3)
    c1.caption(f"Similarity: {result.top_score:.2f}")
    c2.caption(f"Input/output tokens: {result.prompt_tokens}/{result.output_tokens}")
    c3.caption(f"Response: {result.response_time:.2f} s")
    with st.expander("Retrieved source passages", expanded=not result.refused):
        if not result.sources:
            st.info("No relevant passages retrieved.")
        for i, h in enumerate(result.sources, 1):
            st.markdown(f"**[{i}] {h['source']} — {h['section']}**")
            label = "Cited evidence" if h.get("cited") else "Retrieved candidate"
            st.caption(f"{label} · cosine similarity {h['score']:.3f}")
            st.markdown(h["text"])
            if i < len(result.sources):
                st.divider()

def open_workspace(destination):
    st.session_state.workspace = destination


with st.sidebar:
    st.title("⚡ CodeMentor AI")
    st.caption("Programming help · grounded RAG")
    page = st.radio("Workspace", ["Dashboard", "Chat", "Explain code", "Documents", "Evaluation", "How it works"],
                    key="workspace",
                    label_visibility="collapsed")
    st.divider()
    st.subheader("Model settings")
    prompt = st.selectbox("Prompt strategy", ["Zero-shot", "Few-shot"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.0, 0.1)
    max_tokens = st.slider("Maximum new tokens", 16, 128, 64, 8)
    top_k = st.slider("Retrieved passages", 1, 5, 3)
    threshold = st.slider("Evidence threshold", 0.20, 0.80, 0.42, 0.01)
    st.caption(f"Context budget: {CONTEXT_LIMIT} input tokens")
    st.caption("Models run on CPU. No API key required.")
    if st.button("Clear chat"):
        st.session_state.messages = []
    st.divider()
    st.caption("CCP · Large Language Models")

settings = Settings(prompt, temperature, max_tokens, top_k, threshold)
if "engine" not in st.session_state:
    st.session_state.engine = None
    st.session_state.files = []
    st.session_state.messages = []
    st.session_state.errors = []
    index_files(demo_files())

engine = st.session_state.engine

if page == "Dashboard":
    st.html(dashboard_html(st.session_state.files, engine, st.session_state.messages))
    st.subheader("Quick actions")
    actions = [("Ask a question", "Chat"), ("Explain code", "Explain code"),
               ("Manage notes", "Documents"), ("View evaluation", "Evaluation")]
    for column, (label, destination) in zip(st.columns(len(actions)), actions):
        column.button(label, key=f"go_{destination}", on_click=open_workspace,
                      args=(destination,), width="stretch",
                      type="primary" if destination == "Chat" else "secondary")
    st.caption("Session only · Clearing chat or rebuilding the index resets these statistics.")

elif page == "Chat":
    st.markdown('<div class="hero"><p class="eyebrow">CODEMENTOR AI / PYTHON</p><h1>Learn Python with your notes</h1><p>Ask a question, compare the answer with its sources and download your conversation for revision.</p></div>', unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Documents", len(st.session_state.files))
    b.metric("Indexed passages", len(engine.chunks) if engine else 0)
    c.metric("Model", "FLAN-T5 small")
    title, tools = st.columns([2, 1])
    title.markdown("### Conversation")
    export = tools.empty()
    sample = None
    if not st.session_state.messages:
        st.markdown("Try an example or type a question below.")
        examples = (
            "Which collection stores key-value pairs?",
            "Which Python statement terminates the nearest loop?",
            "What exception is raised by dividing by zero?",
        )
        for column, example in zip(st.columns(len(examples)), examples):
            if column.button(example, width="stretch"):
                sample = example
    for q,r in st.session_state.messages:
        with st.chat_message("user"):
            st.write(q)
        with st.chat_message("assistant", avatar="⚡"):
            show_result(r)
    question = st.chat_input("Ask about Python programming…") or sample
    if question:
        if engine is None:
            st.error("Load documents on the Documents page first.")
        else:
            with st.chat_message("user"):
                st.write(question)
            with st.chat_message("assistant", avatar="⚡"):
                try:
                    with st.spinner("Retrieving evidence and generating an answer…"):
                        result = engine.ask(question, settings)
                    st.session_state.messages.append((question,result))
                    show_result(result)
                except Exception as exc:
                    st.error(f"Unable to answer: {exc}")

    if st.session_state.messages:
        export.download_button(
            "Download study notes",
            data=study_notes(st.session_state.messages),
            file_name="codementor-study-notes.txt",
            mime="text/plain",
            on_click="ignore",
            help="Includes questions, answers, evidence checks and cited references. Review before sharing.",
        )

elif page == "Documents":
    st.title("Knowledge base")
    st.caption("Add documents, rebuild the FAISS index and inspect source chunks.")
    a,b = st.columns(2)
    a.metric("Loaded documents", len(st.session_state.files))
    b.metric("Text chunks", len(engine.chunks) if engine else 0)
    st.subheader("Load documents")
    uploaded = st.file_uploader("Upload PDF, DOCX, TXT or Markdown", type=["pdf","docx","txt","md"],
                                accept_multiple_files=True)
    append = st.checkbox("Keep existing documents", value=True)
    left,right = st.columns(2)
    if left.button("Build / update index", type="primary", disabled=not uploaded):
        files = st.session_state.files.copy() if append else []
        existing = {name: raw for name, raw in files}
        existing.update({Path(f.name).name: f.getvalue() for f in uploaded})
        if index_files(list(existing.items())):
            st.success("Documents indexed successfully.")
            st.rerun()
    if right.button("Restore sample notes"):
        if index_files(demo_files()):
            st.rerun()
    for error in st.session_state.errors:
        st.warning(error)
    engine = st.session_state.engine
    if engine:
        st.subheader("Indexed sources")
        df = pd.DataFrame([{"Document": c.source, "Section": c.section,
                            "Characters": len(c.text)} for c in engine.chunks])
        st.dataframe(df, hide_index=True, width="stretch", height=330)
        selected = st.selectbox("Preview a passage", list(range(len(engine.chunks))),
                               format_func=lambda i: engine.chunks[i].source + " / " + engine.chunks[i].section)
        st.info(engine.chunks[selected].text)
    st.caption("Uploads are held in session memory; no code in documents is executed. Scanned PDFs require OCR first.")

elif page == "Evaluation":
    st.title("Evaluation lab")
    st.caption("20 fixed questions · comparison of zero-shot and few-shot prompting")
    st.info("The benchmark always uses the bundled Python notes, not private uploaded documents. Results below are automated proxies, not expert assessment.")
    if st.button("Run 20 questions × 2 prompts", type="primary"):
        try:
            with st.spinner("Preparing benchmark index and warming model…"):
                test_chunks, _ = load_documents(demo_files())
                benchmark = RAGAssistant(test_chunks)
            bar = st.progress(0, text="Running benchmark…")
            df = run_evaluation(benchmark, callback=lambda i,n: bar.progress(i/n, text=f"{i}/{n} responses evaluated"),
                                settings=Settings())
            st.session_state.evaluation = df
            bar.empty()
            st.success("Benchmark complete: 40 responses evaluated.")
        except Exception as exc:
            st.error(f"Evaluation could not finish: {exc}")
    data = st.session_state.get("evaluation")
    source_label = "Live session results"
    if data is None and (BASE / "outputs/evaluation_details.csv").exists():
        data = pd.read_csv(BASE / "outputs/evaluation_details.csv")
        source_label = "Saved benchmark results generated by evaluation.py"
    if data is not None:
        st.caption(source_label)
        summary = summarize(data)
        comparison = summary.set_index("Prompt").T.reset_index().rename(columns={"index": "Metric"})
        st.dataframe(comparison, hide_index=True, width="stretch", height=350)
        st.bar_chart(summary.set_index("Prompt")[["Accuracy (%)","Refusal accuracy (%)","Retrieval recall@k (%)"]], stack=False, height=300)
        st.subheader("Per-question results")
        st.dataframe(data[["id","prompt","question","answer","expected","cited_source","correct","response_seconds"]], hide_index=True, width="stretch")
        st.download_button("Download detailed CSV", data.to_csv(index=False), "evaluation_details.csv", "text/csv")
    else:
        st.warning("No saved results yet. Run the benchmark to calculate real metrics.")
    st.caption("Accuracy requires expected answer terms and correct citation; refusal accuracy uses five out-of-scope questions. Faithfulness is lexical overlap, not a guarantee of factual correctness. Timing excludes initial model download and warm-up.")

elif page == "Explain code":
    st.title("Explain code")
    st.caption("Line-by-line explanation of Python code, written by fixed rules rather than the language model. "
               "Your code is read, never run, so no output is predicted.")
    code = st.text_area("Python code", height=260, max_chars=MAX_CHARS,
                        placeholder="for n in range(3):\n    print(n)")
    if st.button("Explain", type="primary"):
        try:
            steps = explain(code)
        except ValueError as exc:
            st.error(str(exc))
        else:
            for step in steps:
                left, right = st.columns([1, 1])
                left.code(step.code, language="python")
                right.markdown(f"**Line {step.line}** · {step.text}")

else:
    st.title("How the assistant works")
    st.markdown("**1. Load documents → 2. Split into chunks → 3. Embed chunks → 4. Retrieve similar passages → 5. Evidence decision → 6. Generate with local LLM or refuse → 7. Display source citations.**")
    st.markdown(f"**Embedding model:** `{EMBEDDING_MODEL}`  \n**Generation model:** `{LLM_MODEL}`  \n**Index:** FAISS cosine similarity (normalized vectors)  \n**Context:** bounded to {CONTEXT_LIMIT} input tokens")
    st.markdown("### Responsible AI")
    st.write("Use public or approved course documents only. Do not upload secrets or personal data. The model runs locally after its first download and does not execute code in documents. Prompt injection and hallucinations can still occur; retrieval thresholds and lexical checks reduce risk but cannot guarantee correctness. The notes are limited to beginner Python and may omit approaches or languages. Verify code before reuse.")
