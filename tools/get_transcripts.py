"""Download the YouTube transcripts used as the knowledge base into knowledge/.

Usage (from the repository root):  pip install youtube-transcript-api  then  python tools/get_transcripts.py
The Karpathy transcript (about 41,000 words) is split into parts of about 5,000 words so the interviewer can
read only the parts it needs.
"""
import re
import time
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi

KNOWLEDGE = Path(__file__).resolve().parent.parent / "knowledge"
VIDEOS = [
    ("00_karpathy", "Deep Dive into LLMs like ChatGPT (Andrej Karpathy)", "7xTGNNLPyMI"),
    ("01_how_llms_work", "How Large Language Models Work", "5sLYAQS9sWQ"),
    ("02_ai_ml_dl_genai", "AI, Machine Learning, Deep Learning and Generative AI Explained", "qYNweeDHiyU"),
    ("03_transformers", "What are Transformers?", "ZXiruGOCn9s"),
    ("04_context_window", "What is a Context Window? Unlocking LLM Secrets", "-QVoIxEpFkM"),
    ("05_hallucinations", "Why Large Language Models Hallucinate", "cfqtFvWOfg0"),
    ("06_agents_vs_business_rules", "AI Agents vs Business Rules: Which Should Make Decisions?", "i1ZmNUbRGD4"),
    ("07_word_embeddings", "What are Word Embeddings?", "wgfSDrqYMJ4"),
    ("08_vector_database", "What is a Vector Database?", "t9IDoenf-lo"),
    ("09_rag", "What is Retrieval-Augmented Generation?", "T-D1OfcDW1M"),
    ("10_context_vs_prompt_engineering", "Context Engineering vs. Prompt Engineering", "vD0E3EUb8-8"),
    ("11_tool_calling", "What is Tool Calling? Connecting LLMs to Your Data", "h8gMhXYAv1k"),
    ("12_mcp_vs_api", "MCP vs API: Simplifying AI Agent Integration with External Data", "7j1t3UZA1TY"),
    ("13_ai_agents", "What are AI Agents?", "F8NKVhkZZWI"),
    ("14_agents_real_world_workflows", "Building AI Agents for Real-World Problems & Workflows", "4Vg2aVtrX8k"),
    ("15_agent_skills", "What AI Agent Skills Are and How They Work", "Lg-meK5IU8Q"),
    ("16_agent_memory", "The Four Types of Memory Every AI Agent Needs", "BacJ6sEhqMo"),
    ("17_reasoning_models", "What Are Large Reasoning Models?", "enLbj0igyx4"),
    ("18_ai_stack", "What Is an AI Stack?", "RRKwmeyIc24"),
    ("19_prompt_injection", "What Is a Prompt Injection Attack?", "jrHRe9lSqqA"),
    ("20_benchmarks", "What are Large Language Model Benchmarks?", "kDY4TodQwbg"),
    ("21_llm_as_a_judge", "LLM as a Judge: Scaling AI Evaluation Strategies", "trfUBIDeI1Y"),
    ("22_explainable_ai", "What is Explainable AI?", "jFHPEQi55Ko"),
    ("23_synthetic_data", "What is Synthetic Data?", "HIusawrGBN4"),
    ("24_selecting_ai_use_cases", "Select the right AI use case for your business", "C1ecR-sIE1A"),
]


def fetch(video_id):
    transcripts = list(YouTubeTranscriptApi().list(video_id))
    english = [t for t in transcripts if t.language_code.startswith("en")]
    chosen = next((t for t in english if not t.is_generated), english[0])
    return re.sub(r"\s+", " ", " ".join(s.text for s in chosen.fetch().snippets))


def paragraphs(text, size=120):
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]


for name, title, vid in VIDEOS:
    source = f"Source: https://www.youtube.com/watch?v={vid} (transcript)"
    paras = paragraphs(fetch(vid))
    if name == "00_karpathy":
        parts = [paras[i:i + 42] for i in range(0, len(paras), 42)]
        for k, part in enumerate(parts, 1):
            (KNOWLEDGE / f"00_karpathy_part{k:02d}.md").write_text(
                f"# {title}, part {k} of {len(parts)}\n\n{source}\n\n" + "\n\n".join(part) + "\n", encoding="utf-8")
    else:
        (KNOWLEDGE / f"{name}.md").write_text(f"# {title}\n\n{source}\n\n" + "\n\n".join(paras) + "\n", encoding="utf-8")
    print("saved", name)
    time.sleep(1)
