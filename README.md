# PawPal+ — AI-Enhanced Pet Care Scheduler

## Original Project (Modules 1–3)

The original PawPal project was a Python-based pet care task scheduler built in Modules 1–3.
It let pet owners create pets, add care tasks (like walks and feedings), sort them by priority
or time, detect scheduling conflicts, and filter tasks by completion status. The app had a
Streamlit web interface (`app.py`) and a command-line demo (`main.py`).

---

## What This Version Adds (Final Project)

This final version adds an **AI assistant** using **Retrieval-Augmented Generation (RAG)**.

When you ask a pet care question in the app, PawPal AI:
1. **Searches** a built-in pet care knowledge base for relevant facts
2. **Sends** those facts + your question to Groq AI
3. **Returns** a helpful, fact-grounded answer

The AI section is fully integrated into the Streamlit app — it also reads your current
pet schedule, so it can give personalized advice based on what you've added.

---

## Architecture Overview

![System Architecture](assets/architecture.png)

```
User types a question
        |
        v
  [ Streamlit UI — app.py ]
        |
        v
  ask_pawpal(question, owner)   <-- in pawpal_ai.py
        |
        |-- search_facts(question)
        |       |
        |       v
        |   PET_FACTS knowledge base (13 pet care entries)
        |   Keyword search: finds matching facts
        |       |
        |       v
        |   Returns up to 3 relevant facts
        |
        |-- owner.getAllTasks()  (if owner exists)
        |   Returns current pet schedule as extra context
        |
        v
  Build prompt = facts + schedule + question
        |
        v
  Groq API (llama-3.3-70b-versatile)
        |
        v
  AI answer returned to app
        |
        v
  [ Displayed in Streamlit ]
  (with expandable "Sources used" section)
```

**Main components:**
- `pawpal_system.py` — core data classes (Task, Pet, Owner, Scheduler)
- `pawpal_ai.py` — RAG search + Groq API call
- `app.py` — Streamlit web interface
- `test_pawpal.py` — automated test script

---

## Setup Instructions

**Step 1 — Install dependencies**
```
pip install -r requirements.txt
```

**Step 2 — Set your Groq API key**

On Windows (PowerShell):
```
$env:GROQ_API_KEY="your-api-key-here"
```
On Mac/Linux:
```
export GROQ_API_KEY=your-api-key-here
```
You can get a free API key at [console.groq.com](https://console.groq.com).

**Step 3 — Run the app**
```
python -m streamlit run app.py
```

**Step 4 — Run the tests (optional)**
```
python test_pawpal.py
```

---

## Sample Interactions

**Example 1 — Dog exercise question:**
- Input: `"How often should I walk my dog?"`
- Sources found: "Adult dogs need 30-60 minutes of exercise daily. High-energy breeds may need 2+ hours."
- AI Response: "For most adult dogs, a 30-60 minute walk daily is ideal. If your dog is a high-energy breed like a Husky or Border Collie, aim for closer to 2 hours of activity..."

**Example 2 — Cat feeding with schedule context:**
- Input: `"Is my cat's feeding schedule okay?"`
- Sources found: "Cats should be fed 2-3 times per day at consistent times."
- Schedule context: user has "Feed Luna at 10:00 (high priority, daily)" in their schedule
- AI Response: "Your feeding task at 10:00 looks good! Cats do best with 2-3 consistent meals per day. You might consider adding an evening feeding around 6pm to keep a steady routine..."

**Example 3 — Dental health:**
- Input: `"Should I brush my dog's teeth?"`
- Sources found: "Over 80% of pets have dental disease by age 3. Brush teeth 2-3 times per week using pet-safe toothpaste."
- AI Response: "Yes! Dental disease is one of the most common pet health issues. Try to brush your dog's teeth 2-3 times per week with toothpaste made for dogs..."

---

## Design Decisions

**Why RAG instead of just asking the AI directly?**
Without RAG, the AI might give vague or inconsistent answers. By first searching our own
knowledge base and including those facts in the prompt, we ensure the AI's advice is
grounded in specific, curated pet care information.

**Why keyword search instead of embeddings (vector search)?**
For a small knowledge base (13 entries), simple keyword matching works well and is much
easier to understand and debug. Vector embeddings would require extra libraries and an
embedding model — more complexity than needed for this project.

**Why integrate the schedule into the prompt?**
The AI becomes more useful when it can see what tasks already exist. For example, if you
ask "is my cat's feeding schedule okay?" the AI can reference your actual tasks instead
of giving generic advice.

**Why Streamlit?**
Streamlit lets us build a real interactive web app quickly without needing to learn HTML
or JavaScript. It's great for demos and student projects.

---

## Testing Summary

I ran `test_pawpal.py` which includes 11 automated tests across two sections:

- **Core system tests (8 tests):** Covered task creation, task completion, recurring tasks,
  priority sorting, conflict detection, and task filtering. All 8 passed.

- **RAG search tests (4 tests — no API key needed):** Verified that `search_facts()` returns
  relevant results for pet-related queries and returns nothing for nonsense input. All 4 passed.

**Total: 11 out of 11 tests passed.**

One thing I noticed: the RAG search can miss relevant facts if the user uses different
words than what's in the knowledge base (e.g., "physical activity" won't match "exercise").
A future improvement would be to use semantic/embedding-based search so it understands
meaning, not just exact word matches.

---

## Reflection and Ethics

**What are the limitations of this system?**
- The keyword search is basic — it misses synonyms and paraphrased questions.
- The knowledge base is small (13 entries) and covers only common topics.
- The AI can still give incorrect advice if the retrieved facts don't fully cover the question.

**Could this AI be misused?**
- Someone might rely on it for serious medical advice instead of visiting a vet.
- To prevent this, the AI is instructed to recommend professional vet care for health concerns.

**What surprised me during testing?**
- The AI gave noticeably better answers when given retrieved facts vs. no context at all.
  This made RAG's value very clear — it's not just a nice feature, it genuinely improves quality.

**Collaboration with AI during this project:**

I used AI as a helper throughout this project, but the ideas, decisions, and direction came
from me. I built the original PawPal scheduler (Modules 1-3) myself, and for this final
version I decided to add an AI assistant feature. I chose the RAG approach because it made
sense for a pet care app — looking up facts before answering is better than guessing.

- **Helpful instance:** When I got stuck on how to display the retrieved knowledge base sources
  to the user, AI suggested the expandable "Sources used" section in Streamlit, which was a
  great idea I hadn't thought of. It made the RAG feature much more visible and transparent.

- **Flawed instance:** I decided to use Google Gemini as the AI provider since it's free.
  AI helped me set it up, but it kept suggesting wrong model names (gemini-pro, gemini-1.5-flash)
  that didn't work. After several failed attempts, AI suggested switching to Groq instead,
  which worked immediately. This taught me that AI suggestions still need to be tested and
  verified — they don't always work on the first try.

---

## Loom Walkthrough

[Watch the PawPal+ Demo video](https://www.loom.com/share/e4cbbc4582eb41a5b8ebc2de3c7a7efe)

---

## Portfolio Reflection

This project taught me that making AI useful isn't just about calling an API — it's about
giving the AI the right information at the right time. RAG is a practical technique that
any developer can use to make AI responses more accurate and trustworthy. I also learned
that simple solutions (like keyword search) can be effective and are often better starting
points than complex ones.
