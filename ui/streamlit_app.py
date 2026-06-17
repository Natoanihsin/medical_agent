"""Medical AI Agent - Streamlit Web UI with Plan-and-Execute visualization."""
import streamlit as st
import sys, os, glob, json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from rag.knowledge_base import KnowledgeBase
from api.llm_client import LLMClient
from core.agent import MedicalAgent

st.set_page_config(page_title="Medical AI Agent", page_icon=":hospital:", layout="wide")

st.markdown("""
<style>
    .stApp {max-width: 1200px; margin: 0 auto;}
    .chat-header {text-align: center; padding: 20px 0; background: linear-gradient(135deg, #1a5276, #2e86c1); border-radius: 16px; margin-bottom: 20px; color: white;}
    .chat-header h1 {margin: 0; font-size: 2em;}
    .chat-header p {margin: 5px 0 0; opacity: 0.9;}
    .stChatMessage {border-radius: 12px !important;}
    .step-plan {border-left: 3px solid #e67e22; padding: 6px 12px; margin: 4px 0; background: #fef9e7; border-radius: 4px;}
    .step-thought {border-left: 3px solid #2e86c1; padding: 6px 12px; margin: 4px 0; background: #eaf2f8; border-radius: 4px;}
    .step-action {border-left: 3px solid #27ae60; padding: 6px 12px; margin: 4px 0; background: #eafaf1; border-radius: 4px;}
    .step-observation {border-left: 3px solid #8e44ad; padding: 6px 12px; margin: 4px 0; background: #f4ecf7; border-radius: 4px;}
    .step-other {border-left: 3px solid #95a5a6; padding: 6px 12px; margin: 4px 0; background: #f8f9fa; border-radius: 4px;}
</style>
""", unsafe_allow_html=True)

# === Session State ===
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = None

def init_agent(api_key, base_url, model):
    kb = KnowledgeBase(data_file="clean_medical_data.jsonl")
    llm = LLMClient(api_key=api_key, base_url=base_url, model=model)
    agent = MedicalAgent(kb=kb, llm=llm)
    st.session_state.agent = agent
    return agent

def reset_chat():
    st.session_state.messages = []
    if st.session_state.agent:
        st.session_state.agent.reset()

def step_html(step):
    """Convert a step into styled HTML."""
    if step.startswith("[Plan] "):
        return f'<div class="step-plan">📋 {step[7:]}</div>'
    if step.startswith("[Thought] "):
        return f'<div class="step-thought">💭 {step[10:]}</div>'
    if step.startswith("[Action] "):
        return f'<div class="step-action">🔧 {step[9:]}</div>'
    if step.startswith("[Observation] "):
        return f'<div class="step-observation">📊 {step[14:]}</div>'
    if step.startswith("[Error] "):
        return f'<div class="step-other" style="border-color:#e74c3c">❌ {step[8:]}</div>'
    return f'<div class="step-other">{step}</div>'

# === Header ===
st.markdown("""
<div class="chat-header"><h1>🏥 Medical AI Agent</h1>
<p>Plan-and-Execute · ReAct Reasoning · RAG Knowledge Base</p></div>
""", unsafe_allow_html=True)

# === Sidebar ===

def show_logs_page():
    import glob, json
    log_files = sorted(glob.glob("logs/*.json"), reverse=True)
    st.markdown("### 📊 Agent Run Logs")
    if not log_files:
        st.info("No logs yet. Start chatting to record agent runs.")
        return
    runs = []
    for f in log_files:
        try:
            with open(f, encoding='utf-8') as fh:
                runs.append(json.load(fh))
        except:
            pass
    if not runs:
        st.info("No valid log data found.")
        return
    durs = [r.get("total_duration", 0) for r in runs]
    tools = sum(r.get("tool_count", 0) for r in runs)
    errs = sum(r.get("error_count", 0) for r in runs)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Runs", len(runs))
    col2.metric("Avg Duration", f"{sum(durs)/len(durs):.1f}s")
    col3.metric("Tool Calls", tools)
    col4.metric("Errors", errs)
    st.markdown("---")
    for run in runs:
        label = run.get("user_input","?")[:50] + " (" + str(run.get("total_duration",0)) + "s, " + str(len(run.get("tool_calls",[]))) + " tools)"
        if run.get("error_count", 0) > 0: label += " ❌"
        with st.expander(label):
            if run.get("plan"):
                st.markdown("**Plan:** " + str(run["plan"]))
            for s in run.get("agent_steps", run.get("steps", [])):
                if isinstance(s, str):
                    st.markdown(step_html(s), unsafe_allow_html=True)
                elif isinstance(s, dict):
                    st.markdown(f"**{s.get('type','')}:** {s.get('content','')[:100]}")
            if run.get("tool_calls"):
                st.markdown("**Tools called:**")
                for t in run["tool_calls"]:
                    st.code(t["tool"] + "(" + str(t.get("params","")) + ") - " + str(t.get("duration_sec",0)) + "s")
            if run.get("errors"):
                st.error(str(run["errors"]))
            with st.expander("Raw JSON"):
                st.json(run)

# === Page Navigation ===
page = st.sidebar.radio("", [":speech_balloon: Chat", ":bar_chart: Logs"], horizontal=True)

if page == ":bar_chart: Logs":
    with st.sidebar:
        st.markdown("### 📊 Logs")
        log_files_count = len(glob.glob("logs/*.json"))
        st.caption(f"Files: {log_files_count}")
    show_logs_page()
    st.stop()


with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input("API Key", type="password", value=os.getenv("LLM_API_KEY", ""), placeholder="Leave empty for keyword mode")
    base_url = st.text_input("Base URL", value=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"))
    model_name = st.text_input("Model", value=os.getenv("LLM_MODEL", "deepseek-chat"))
    
    if st.button("Apply", use_container_width=True, type="primary"):
        init_agent(api_key, base_url, model_name)
        st.rerun()
    if st.session_state.agent:
        if st.session_state.agent.llm.is_configured():
            st.success(":white_check_mark: LLM: " + st.session_state.agent.llm.model)
        else:
            st.info(":keyboard: Keyword Mode")
    st.markdown("---")
    
    st.markdown("---")
    st.markdown("### 💬 Example Questions")
    examples = ["I have headache and fever for 3 days", "What are symptoms of pneumonia?", "Can I take ibuprofen with amoxicillin?", "Stomach pain and nausea, what could it be?", "Should I see a doctor for my cough?"]
    for i, ex in enumerate(examples):
        if st.button(ex, use_container_width=True, key=f"ex_{i}"):
            st.session_state.pending = ex
            st.rerun()
    
    st.markdown("---")
    if st.button("🗑️ Reset Chat", use_container_width=True):
        reset_chat()
        st.rerun()
    
    if st.session_state.agent:
        mem = st.session_state.agent.memory
        st.markdown("---")
        st.markdown("### 📊 Memory Status")
        st.caption(f"Short-term: {len(mem.short_term)} turns")
        if mem.long_term_summary:
            st.caption(f"Long-term summary: {mem.long_term_summary[:60]}...")

# === Main Chat ===
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("steps"):
            with st.expander("🔍 View Reasoning Steps", expanded=False):
                for s in msg["steps"]:
                    st.markdown(step_html(s), unsafe_allow_html=True)

# Handle pending question from example buttons
pending = st.session_state.pop("pending", None)

# Chat input
prompt = st.chat_input("Ask a medical question...") or pending

if prompt:
    if not st.session_state.agent:
        init_agent(api_key, base_url, model_name)

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Planning and analyzing..."):
            answer, steps = st.session_state.agent.process_message(prompt)
        st.markdown(answer)
        if steps:
            with st.expander("🔍 View Reasoning Steps", expanded=True):
                for s in steps:
                    st.markdown(step_html(s), unsafe_allow_html=True)

    st.session_state.messages.append({"role": "assistant", "content": answer, "steps": steps})
    st.rerun()
