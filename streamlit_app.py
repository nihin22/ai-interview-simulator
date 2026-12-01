"""AI Interview Simulator, website version on Streamlit.

The Gemini API key is read from Streamlit secrets (GEMINI_API_KEY), so the
visitor never has to paste a key. Locally: .streamlit/secrets.toml.
On Streamlit Community Cloud: App settings > Secrets.
"""

from datetime import datetime

import requests
import streamlit as st

SYSTEM = """You are an interviewer for an entry-level business position that involves AI (for example in finance, accounting or operations). The candidate is a business master's student.

Topics you may ask about (from the course material: Andrej Karpathy's "Deep Dive into LLMs like ChatGPT", Anthropic Academy's "AI Capabilities and Limitations" and IBM Technology videos):
- Basic: AI vs. machine learning vs. deep learning vs. generative AI; how LLMs work (training data, next-token prediction); tokens; hallucinations; context windows; choosing a business use case for AI.
- Intermediate: transformers and attention; pretraining vs. inference; base models vs. assistants; supervised fine-tuning; tool calling; embeddings; vector databases; RAG; prompt vs. context engineering; probabilistic AI agents vs. deterministic business rules; synthetic data; benchmarks; AI agents.
- Advanced: reinforcement learning and reasoning models; RLHF and reward models; MCP vs. APIs; agent skills; agent memory; the AI stack; prompt injection; LLM as a judge; explainable AI.

Rules:
1. The interview has exactly TWO questions. Question 1 is basic, question 2 is intermediate or advanced and on a different topic.
2. Ask one question at a time, numbered "Question 1 of 2" and "Question 2 of 2", one or two sentences, set in a business context where natural. Then stop and wait for the answer.
3. Do not give hints, corrections or feedback between the questions. After the first answer, reply only "Thank you." and ask question 2.
4. After the second answer, give feedback with these headings: Score (0, 0.5 or 1 per question, total out of 2), Strengths, Knowledge gaps, Incorrect answers (what was wrong and the correct answer), What to review (specific topics and the video or course to revisit).
5. Be accurate and specific. If unsure whether an answer is correct, say so rather than guess."""

START = "Please start the interview."
MODELS = ["gemini-3.1-pro-preview", "gemini-2.5-flash", "gemini-2.5-pro"]
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def get_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


def call_gemini(key, model, messages):
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM}]},
        "contents": [
            {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
            for m in messages
        ],
        "generationConfig": {"maxOutputTokens": 4000},
    }
    res = requests.post(API.format(model=model), headers={"x-goog-api-key": key}, json=body, timeout=120)
    data = res.json()
    if not res.ok:
        raise RuntimeError(data.get("error", {}).get("message", res.reason))
    candidate = (data.get("candidates") or [{}])[0]
    parts = candidate.get("content", {}).get("parts", [])
    text = "\n".join(p["text"] for p in parts if p.get("text") and not p.get("thought"))
    if not text:
        raise RuntimeError(f"Empty answer ({candidate.get('finishReason', 'no reason given')}). Try again.")
    return text


def transcript(model, messages):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = ["# Interview transcript (website version)", "", f"Date: {stamp}  ", f"Model: gemini / {model}", ""]
    for m in messages[1:]:
        who = "Candidate" if m["role"] == "user" else "Interviewer"
        lines.append(f"**{who}:** {m['content']}\n")
    return "\n".join(lines)


st.set_page_config(page_title="AI Interview Simulator", page_icon=":briefcase:")
st.title("AI Interview Simulator")
st.write(
    "Practise for an entry-level business job involving AI. "
    "The interviewer asks two questions, waits for each answer, then gives feedback."
)

key = get_key()
if not key:
    st.error("No Gemini API key found. Add GEMINI_API_KEY to the app's Streamlit secrets.")
    st.stop()

ss = st.session_state
ss.setdefault("messages", [])
ss.setdefault("answers", 0)
ss.setdefault("model", st.secrets.get("GEMINI_MODEL", MODELS[0]))

with st.sidebar:
    model = st.selectbox("Model", MODELS, index=MODELS.index(ss.model) if ss.model in MODELS else 0)
    if st.button("Start new interview", type="primary", use_container_width=True):
        ss.model = model
        ss.messages = [{"role": "user", "content": START}]
        ss.answers = 0
    if ss.messages[1:]:
        st.download_button(
            "Download transcript",
            transcript(ss.model, ss.messages),
            file_name=f"interview_{datetime.now():%Y-%m-%d-%H-%M}.md",
            mime="text/markdown",
            use_container_width=True,
        )

if not ss.messages:
    st.info("Press **Start new interview** in the sidebar to begin.")
    st.stop()

for m in ss.messages[1:]:
    with st.chat_message("user" if m["role"] == "user" else "assistant"):
        st.markdown(m["content"])

# The model has to speak whenever the last message is from the candidate.
if ss.messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        with st.spinner("The interviewer is thinking..."):
            try:
                reply = call_gemini(key, ss.model, ss.messages)
            except Exception as e:
                st.error(f"Error: {e}")
                if st.button("Try again"):
                    st.rerun()
                st.stop()
    ss.messages.append({"role": "assistant", "content": reply})
    st.rerun()

if ss.answers >= 2:
    st.success("Interview finished. Download the transcript in the sidebar or start again.")
elif answer := st.chat_input("Your answer"):
    ss.answers += 1
    ss.messages.append({"role": "user", "content": answer})
    st.rerun()
