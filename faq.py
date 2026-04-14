import json
import os

# Load the dataset once when the module is imported.
# We don't reload it on every request — that would be slow.
BASE_DIR = os.path.dirname(__file__)
with open(os.path.join(BASE_DIR, "data", "dataset.json"), "r", encoding="utf-8") as f:
    DATASET = json.load(f)


def get_faq_answer(user_message: str, lang: str = "en") -> str | None:
    """
    Try to find a FAQ answer by matching keywords in the user's message.

    Args:
        user_message: the raw text the user typed
        lang: "en" or "fr"

    Returns:
        A string answer if a match is found, or None if no match.
    """

    # Normalize the message: lowercase and strip whitespace.
    # This means "What ARE microgreens?" matches the same as "what are microgreens"
    message = user_message.lower().strip()

    # Grab the correct FAQ list based on language
    faq_list = DATASET["faq"].get(lang, DATASET["faq"]["en"])

    best_match = None
    best_score = 0

    for entry in faq_list:
        score = 0

        # Count how many keywords from this FAQ entry appear in the user's message
        for keyword in entry["keywords"]:
            if keyword.lower() in message:
                score += 1

        # Keep track of the entry with the most keyword matches
        if score > best_score:
            best_score = score
            best_match = entry

    # Only return an answer if at least 1 keyword matched.
    # This prevents returning a random answer when nothing matches.
    if best_score >= 1:
        return best_match["answer"]

    return None  # No match found — advanced mode should handle this