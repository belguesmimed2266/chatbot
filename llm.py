import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(__file__)
with open(os.path.join(BASE_DIR, "data", "dataset.json"), "r", encoding="utf-8") as f:
    DATASET = json.load(f)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def build_context(lang: str = "en") -> str:
    knowledge = DATASET["knowledge"][lang]
    return f"""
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


def build_system_prompt(lang: str = "en") -> str:
    context = build_context(lang)

    if lang == "fr":
        return f"""Tu es un assistant expert en micropousses, amical et pédagogue.
Tu réponds TOUJOURS en français, de manière claire et précise.
Tu te souviens de tout ce qui a été dit dans la conversation.
Tu t'appuies sur les connaissances suivantes :

{context}

Règles :
- Réponds uniquement aux questions liées aux micropousses.
- Si une question est hors sujet, redirige poliment.
- Sois précis, pratique et encourageant."""

    return f"""You are a friendly and knowledgeable microgreens expert assistant.
You ALWAYS respond in English, clearly and precisely.
You remember everything said in the conversation so far.
You use the following knowledge base to answer accurately:

{context}

Rules:
- Only answer questions related to microgreens.
- If a question is off-topic, politely redirect.
- Be practical, specific, and encouraging."""


def get_llm_answer(user_message: str, history: list, lang: str = "en") -> tuple[str, list]:
    """
    user_message: the new message from the user
    history: list of previous messages [{"role": "user/assistant", "content": "..."}]
    
    Returns the answer AND the updated history.
    """

    # Build the full messages list:
    # system prompt first, then the entire conversation history, then the new message
    messages = [
        {"role": "system", "content": build_system_prompt(lang)}
    ]

    # Add all previous exchanges so the model remembers them
    messages.extend(history)

    # Add the new user message
    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
        )
        answer = response.choices[0].message.content

        # Update history with this exchange
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": answer})

        return answer, history

    except Exception as e:
        error_msg = ("Désolé, problème technique. Réessayez."
                     if lang == "fr"
                     else "Sorry, technical issue. Please try again.")
        return error_msg, history