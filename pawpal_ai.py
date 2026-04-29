# pawpal_ai.py
# AI module for PawPal+
# Uses RAG (Retrieval-Augmented Generation):
#   Step 1 - Search a pet care knowledge base for relevant facts
#   Step 2 - Send those facts + the user's question to Gemini
#   Step 3 - Return Gemini's answer

import os
from groq import Groq

# Configure Groq client with your API key
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# --- Knowledge Base ---
# A list of pet care facts the AI can search through before answering.
# Each entry has a "topic" (keywords to match) and a "fact" (the actual info).
PET_FACTS = [
    {
        "topic": "dog exercise walk activity energy run",
        "fact": "Adult dogs need 30-60 minutes of exercise daily. High-energy breeds like Huskies may need 2+ hours. Morning walks help reduce anxiety."
    },
    {
        "topic": "cat feeding food meal schedule kitten",
        "fact": "Cats should be fed 2-3 times per day at consistent times. Kittens under 6 months need 3-4 meals. Free-feeding can cause weight gain."
    },
    {
        "topic": "dog feeding food meal schedule puppy",
        "fact": "Adult dogs should eat twice a day, about 8-12 hours apart. Puppies need 3 meals per day. Avoid feeding right before or after exercise."
    },
    {
        "topic": "vaccine vaccination vet health dog cat rabies annual",
        "fact": "Dogs need annual vaccines for rabies, distemper, and parvovirus. Cats need vaccines for rabies and feline herpesvirus. Keep records updated."
    },
    {
        "topic": "dog grooming brush bath nail trim hygiene coat",
        "fact": "Most dogs need brushing 2-3 times per week. Bathe every 4-8 weeks. Trim nails every 3-4 weeks. Check ears weekly for signs of infection."
    },
    {
        "topic": "cat grooming brush bath nail coat hygiene",
        "fact": "Short-haired cats self-groom but benefit from weekly brushing. Long-haired cats need daily brushing. Most cats do not need baths."
    },
    {
        "topic": "cat dog play playtime toys enrichment boredom mental",
        "fact": "Cats need 15-20 minutes of interactive play twice a day. Dogs benefit from fetch and puzzle toys. Mental stimulation is just as important as physical exercise."
    },
    {
        "topic": "cat dog sleep rest nap bed puppy kitten",
        "fact": "Adult cats sleep 12-16 hours a day. Dogs sleep 12-14 hours. Puppies and kittens sleep even more. Always give them a quiet, comfortable resting spot."
    },
    {
        "topic": "water hydration drink health dog cat fountain",
        "fact": "Dogs need about 1 ounce of water per pound of body weight daily. Cats often don't drink enough — a water fountain can help encourage them."
    },
    {
        "topic": "vet checkup health annual senior dog cat medical",
        "fact": "Healthy adult pets need annual vet checkups. Senior pets (dogs 7+, cats 8+) should visit every 6 months. Regular visits catch issues early."
    },
    {
        "topic": "anxiety separation behavior stress dog cat barking destructive",
        "fact": "Signs of separation anxiety include destructive behavior and excessive barking. Consistent daily routines and puzzle feeders can help reduce anxiety."
    },
    {
        "topic": "training behavior dog cat positive reinforcement command treat",
        "fact": "Positive reinforcement (treats and praise) works best for training both dogs and cats. Keep sessions short (5-10 minutes) and always end on a success."
    },
    {
        "topic": "dental teeth brush dog cat oral health gum toothpaste",
        "fact": "Over 80% of pets have dental disease by age 3. Brush teeth 2-3 times per week using pet-safe toothpaste. Annual professional cleanings are recommended."
    },
]


def search_facts(question):
    """
    Search the knowledge base for facts that match the question.
    This is the RAG retrieval step — we look things up before answering.
    Returns a list of matching fact strings (up to 3).
    """
    question_words = set(question.lower().split())
    matches = []

    for entry in PET_FACTS:
        topic_words = set(entry["topic"].lower().split())
        # Check if any word in the question appears in the topic keywords
        if question_words & topic_words:
            matches.append(entry["fact"])

    # Return up to 3 matches so the prompt stays short
    return matches[:3]


def ask_pawpal(question, owner=None, chat_history=None):
    """
    Ask PawPal AI a question.

    How it works (RAG):
      1. Search the knowledge base for relevant facts
      2. Build a prompt that includes those facts + the user's schedule
      3. Send the prompt to Groq and return the answer

    Parameters:
      question (str) — the user's pet care question
      owner (Owner) — optional, the user's Owner object with pet schedule data

    Returns a dict with:
      "answer"  — Gemini's response
      "sources" — list of knowledge base facts that were used
    """
    # Step 1: Retrieve relevant facts (RAG)
    retrieved_facts = search_facts(question)

    # Step 2: Build context string from retrieved facts
    knowledge_context = ""
    if retrieved_facts:
        knowledge_context = "Here are some relevant pet care facts:\n"
        for fact in retrieved_facts:
            knowledge_context += f"- {fact}\n"
        knowledge_context += "\n"

    # Step 3: Add the user's current schedule if available
    schedule_context = ""
    if owner:
        tasks = owner.getAllTasks()
        if tasks:
            schedule_context = "The owner's current pet task schedule:\n"
            for task in tasks:
                schedule_context += (
                    f"- {task.getName()} at {task.getTime()} "
                    f"({task.getPriority()} priority, {task.getFrequency()})\n"
                )
            schedule_context += "\n"

    # Step 4: Combine everything into one prompt for Gemini
    full_prompt = f"{knowledge_context}{schedule_context}User question: {question}"

    # Step 5: Build messages list including past conversation
    messages = [
        {
            "role": "system",
            "content": (
                "You are PawPal AI, a friendly and helpful pet care assistant. "
                "Use the provided facts to give accurate, helpful advice. "
                "Keep your answer short and easy to understand."
            )
        }
    ]

    # Add previous messages so the AI remembers the conversation
    if chat_history:
        for msg in chat_history:
            if msg["role"] == "user":
                messages.append({"role": "user", "content": msg["text"]})
            elif msg["role"] == "ai":
                messages.append({"role": "assistant", "content": msg["text"]})

    # Add the current question with retrieved facts
    messages.append({"role": "user", "content": full_prompt})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    return {
        "answer": response.choices[0].message.content,
        "sources": retrieved_facts
    }
