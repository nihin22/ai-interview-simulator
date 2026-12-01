# AI Interview Simulator

Practice for the knowledge part of the oral exam in *AI in Accounting and Business*: a mock interview for an entry-level business position involving AI. There are two versions.

## 1. Website version (simple)

**Live:** https://nihin22.github.io/ai-interview-simulator/

A single page (`docs/index.html`) that calls the Anthropic API directly from the browser. The interviewer asks one question, waits for the answer, asks a second question, waits again, and then gives feedback (score, strengths, knowledge gaps, incorrect answers, what to review). You enter your own Anthropic API key; it is sent only to `api.anthropic.com` and is stored in your browser only if you tick "remember". The transcript can be downloaded as Markdown.

## 2. Project version (runs locally)

A project for Claude Code that runs a five-minute interview from the course material.

1. Clone the repository and open a terminal in it.
2. Start Claude Code (`claude`) and type **start an interview**.

`CLAUDE.md` imports `AGENTS.md`, which tells the assistant to run the skill in `.claude/skills/interview/SKILL.md` when an interview is requested. The skill:

- picks 6 topics from `knowledge/INDEX.md`: 2 basic, 2 intermediate, 2 advanced, varying topics between interviews;
- reads the knowledge files for those topics, so questions and feedback rest on the course material;
- asks one question at a time and waits, with no hints until the end;
- ends with a score, strengths, knowledge gaps, incorrect answers with the correct answer, and the specific files to review;
- saves the transcript in `transcripts/`.

### Knowledge base (`knowledge/`)

| Source | Files |
|---|---|
| Andrej Karpathy, *Deep Dive into LLMs like ChatGPT* (YouTube transcript, 9 parts) | `00_karpathy_part01.md` – `00_karpathy_part09.md` |
| The 24 IBM Technology videos listed in the case (YouTube transcripts) | `01_how_llms_work.md` – `24_selecting_ai_use_cases.md` |
| Anthropic Academy, *AI Capabilities and Limitations* | `anthropic_course/` (module outline; the readings require a Coursera login and can be pasted in) |

`tools/get_transcripts.py` downloads the transcripts again.

## Transcripts

`transcripts/` holds one complete interview from each version.
