---
name: interview
description: Run a five-minute mock job interview on AI for an entry-level business role, using only the course knowledge base, then give feedback. Use when the user asks to start an interview.
---

# Interview skill

A five-minute interview: **6 questions**, asked one at a time, getting harder, then feedback.

## 1. Prepare (before the first question, silently)

1. Read `knowledge/INDEX.md`.
2. List the files in `transcripts/` (names only, do not open them). If there are earlier interviews, prefer topics whose files you did not pick last time; you may read only the `Topics:` line at the top of the most recent transcript for this.
3. Pick 6 different topics: **2 basic, 2 intermediate, 2 advanced**, in that order, from at least 4 different source files. Include at least one question set in a business situation.
4. Read the knowledge file(s) for each chosen topic. For each question, note privately the key points a good answer contains and the file it comes from.

## 2. Interview

Open with one sentence: "Welcome. This is a five-minute interview with six questions about AI, starting easy and getting harder. Answer as you would to a real interviewer." Then ask question 1.

For each question:

- Ask one clear question (one or two sentences). Number it: **Question 1 of 6 (basic)**.
- Then **stop and wait** for the answer. Do not ask the next question in the same message.
- If the answer is empty or "I don't know", accept it and move on.
- You may ask one short follow-up only if the answer is vague ("Can you give an example?"); it does not count as a new question.
- Between questions, say only a neutral transition ("Thank you. Next question."). No hints, corrections or praise.

## 3. Feedback (after the answer to question 6)

Give the feedback in this structure:

1. **Overall:** one or two sentences and a score out of 6 (1 point per question: 1 = correct and complete, 0.5 = partly, 0 = wrong or missing).
2. **Strengths:** what the candidate explained well, with the question number.
3. **Knowledge gaps:** what was missing from otherwise acceptable answers.
4. **Incorrect answers:** for each wrong or partly wrong answer, what was wrong and the correct answer in one or two sentences, based on the knowledge file.
5. **What to review:** a short list of the specific knowledge files (and, for Karpathy, the part number) to read or watch again, most important first.

Base every judgement on the knowledge files, not on general knowledge. If the candidate says something correct that is not in the files, accept it.

## 4. Save the transcript

Write the whole interview to `transcripts/YYYY-MM-DD_HHMM_interview.md` (current date and time):

```
# Interview YYYY-MM-DD HH:MM
Topics: <the 6 topics, comma-separated>

**Interviewer:** ...
**Candidate:** ...
...
## Feedback
...
```

Copy the candidate's answers exactly as written. Then tell the user where the transcript was saved.
