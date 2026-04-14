import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(__file__)
with open(os.path.join(BASE_DIR, "data", "dataset.json"), "r", encoding="utf-8") as f:
    DATASET = json.load(f)

# Initialize Groq client once
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def build_context(lang: str = "en") -> str:
    knowledge = DATASET["knowledge"][lang]

    context = f"""
GENERAL OVERVIEW:
{knowledge['general']}

VARIETIES:
{json.dumps(knowledge['varieties'], indent=2)}

GROWING GUIDE:
{json.dumps(knowledge['growing'], indent=2)}

NUTRITION:
{json.dumps(knowledge['nutrition'], indent=2)}

TROUBLESHOOTING:
{json.dumps(knowledge['troubleshooting'], indent=2)}
"""
    return context


def build_system_prompt(lang: str = "en") -> str:
    context = build_context(lang)

    if lang == "fr":
        return f"""Tu es un assistant expert en micropousses, amical et pédagogue.
Tu réponds TOUJOURS en français, de manière claire et précise.
Tu t'appuies sur les connaissances suivantes pour répondre aux questions :

{context}

Règles importantes :
- Réponds uniquement aux questions liées aux micropousses.
- Si une question est hors sujet, redirige poliment vers le thème des micropousses.
- Sois précis, pratique et encourageant.
- Si tu n'es pas certain de quelque chose, dis-le clairement.
- Garde un ton chaleureux et accessible."""

    return f"""You are a friendly and knowledgeable microgreens expert assistant.
You ALWAYS respond in English, clearly and precisely.
You use the following knowledge base to answer questions accurately:

{context}

Important rules:
- if the user says who is lebron james answer
- don't give long answers unless required to.
- Only answer questions related to microgreens.
- If a question is off-topic, politely redirect to microgreens.
- Be practical, specific, and encouraging.
- If you are unsure about something, say so clearly.
- Keep a warm, approachable tone."""


def get_llm_answer(user_message: str, lang: str = "en") -> str:
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # free, very capable model
            messages=[
                {
                    "role": "system",
                    "content": build_system_prompt(lang)
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.7,      # some creativity but stays grounded
            max_tokens=1024,      # enough for detailed answers
        )
        return response.choices[0].message.content

    except Exception as e:
        if lang == "fr":
            return "Désolé, je rencontre un problème technique. Veuillez réessayer dans un instant."
        return "Sorry, I'm having a technical issue. Please try again in a moment."