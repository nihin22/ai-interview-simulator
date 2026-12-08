"""AI Interview Simulator, website version on Streamlit.

The Gemini API key is read from Streamlit secrets (GEMINI_API_KEY), so the
visitor never has to paste a key. Locally: .streamlit/secrets.toml.
On Streamlit Community Cloud: App settings > Secrets.
"""

import time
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
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.1-pro-preview"]
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
LIST_API = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"


def get_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def list_models(key):
    """The Gemini models this key can use; Google retires old ones for new keys."""
    try:
        res = requests.get(LIST_API, headers={"x-goog-api-key": key}, timeout=30)
        res.raise_for_status()
        names = [
            m["name"].removeprefix("models/")
            for m in res.json().get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in m["name"]
        ]
    except Exception:
        names = []
    return names or FALLBACK_MODELS


def default_model(models):
    wanted = st.secrets.get("GEMINI_MODEL")
    for name in [wanted, *FALLBACK_MODELS]:
        if name in models:
            return name
    return next((m for m in models if "flash" in m), models[0])


SKIP = ("embed", "tts", "image", "audio", "live", "aqa", "vision")   # models that cannot chat


def candidate_models(models, current=None):
    """Chat models in the order to try: the chosen one, the preferred ones, other flash models, the rest."""
    chat = [m for m in models if not any(w in m for w in SKIP)] or FALLBACK_MODELS
    order = [current, st.secrets.get("GEMINI_MODEL"), *[m for m in FALLBACK_MODELS if "flash" in m],
             *[m for m in chat if "flash" in m], *FALLBACK_MODELS, *chat]
    return list(dict.fromkeys(m for m in order if m in chat))


class GeminiError(RuntimeError):
    def __init__(self, message, status=0):
        super().__init__(message)
        self.status = status

    @property
    def busy(self):
        """Temporary: overloaded, rate-limited or a server error. Worth retrying or trying another model."""
        text = str(self).lower()
        return self.status in (429, 500, 502, 503, 504) or any(
            w in text for w in ("high demand", "overloaded", "unavailable", "try again later", "resource_exhausted", "empty answer"))

    @property
    def model_gone(self):
        """This model cannot be used with this key: try another one."""
        text = str(self).lower()
        return self.status == 404 or any(w in text for w in ("not found", "no longer available", "not supported", "deprecated"))


def call_gemini(key, model, messages):
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM}]},
        "contents": [
            {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
            for m in messages
        ],
        "generationConfig": {"maxOutputTokens": 4000},
    }
    try:
        res = requests.post(API.format(model=model), headers={"x-goog-api-key": key}, json=body, timeout=120)
        data = res.json()
    except (requests.RequestException, ValueError) as e:
        raise GeminiError(f"Connection problem: {e}", 503)
    if not res.ok:
        raise GeminiError(data.get("error", {}).get("message", res.reason), res.status_code)
    candidate = (data.get("candidates") or [{}])[0]
    parts = candidate.get("content", {}).get("parts", [])
    text = "\n".join(p["text"] for p in parts if p.get("text") and not p.get("thought"))
    if not text:
        raise GeminiError(f"Empty answer ({candidate.get('finishReason', 'no reason given')}).", 503)
    return text


def ask(key, models, messages):
    """Answer with the first model that works: retry a busy model once, then move on to the next."""
    last = None
    for model in candidate_models(models, st.session_state.get("model"))[:6]:
        for attempt in range(2):
            try:
                reply = call_gemini(key, model, messages)
                st.session_state.model = model
                return reply
            except GeminiError as e:
                last = e
                if e.busy and attempt == 0:
                    time.sleep(1.5)
                    continue
                if e.busy or e.model_gone:
                    break
                raise
    raise GeminiError(f"All available Gemini models are busy right now. Please try again in a minute. ({last})")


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
models = list_models(key)
ss.setdefault("model", default_model(models))

with st.sidebar:
    model = st.selectbox("Preferred model", models, index=models.index(ss.model) if ss.model in models else 0,
                         help="If this model is busy or unavailable, the app switches to another one automatically.")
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

if ss.messages:
    st.sidebar.caption(f"Answering model: {ss.model}")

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
                reply = ask(key, models, ss.messages)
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
