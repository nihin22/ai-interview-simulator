# Interview transcript (website version)

Date: 2026-12-23 23:09  
Model: gemini / gemini-3.8-flash

**Interviewer:** **Question 1 of 2:** In operations, teams often explore generative AI tools to draft internal reports, but leadership frequently worries about "hallucinations." Could you explain what a hallucination is in the context of large language models and why it happens during text generation?

**Candidate:** A hallucination is when an AI model states something false as if it were fact. It happens because the model predicts likely text rather than checking facts, so when it lacks information, it can fill the gap with something plausible. That's why I'd give it reliable source data and have a person verify key facts before a report is shared.

**Interviewer:** Thank you.

**Question 2 of 2:** In finance, companies often implement Retrieval-Augmented Generation (RAG) to query proprietary financial statements. How do vector embeddings and vector databases enable this retrieval process?

**Candidate:** Embeddings turn text into numbers that capture meaning, and a vector database stores them and quickly finds the passages closest in meaning to a question. Those passages are given to the language model, so its answer is based on the company's own documents. In finance, I'd add filters for company and period, plus source references, because similar passages can contain very different figures.

**Interviewer:** ### Score
* **Question 1:** 1 / 1
* **Question 2:** 1 / 1
* **Total Score:** 2 / 2

---

### Strengths
* **Clear, accessible technical explanations:** You accurately described the core mechanics of both topics without getting lost in unnecessary jargon. You correctly identified next-token prediction/plausibility as the root cause of hallucinations, and accurately defined embeddings as numerical representations of semantic meaning.
* **Strong business grounding:** In both answers, you naturally bridged theory to operational practice—proposing human-in-the-loop verification for hallucination risk in Question 1, and metadata filtering (e.g., entity, time period) along with citation tracking for financial RAG systems in Question 2.

---

### Knowledge gaps
* None identified based on the questions asked. Your answers covered both the technical fundamentals and appropriate real-world mitigations.

---

### Incorrect answers
* None. Both answers were accurate and complete.

---

### What to review
To build further on your strong foundation as you prepare for advanced business AI roles:
* **Advanced RAG Architectures:** Explore hybrid search (combining keyword/BM25 search with vector search) and re-ranking models, which are critical in finance where exact figures or specific financial line items might be missed by pure semantic similarity. *(Topic: RAG & Vector Databases — IBM Technology / Anthropic Academy)*
* **Reasoning Models and Verification:** Review how newer reasoning models (e.g., chain-of-thought) approach multi-step arithmetic and document analysis compared to standard next-token predictors. *(Topic: Reinforcement Learning & Reasoning — Andrej Karpathy's "Deep Dive into LLMs")*
