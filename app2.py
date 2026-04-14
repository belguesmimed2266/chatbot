from flask import Flask, request, jsonify
from faq import get_faq_answer
from llm import get_llm_answer

app = Flask(__name__)


@app.route("/chat/basic", methods=["POST"])
def chat_basic():
    """
    Basic mode endpoint — keyword matching only.
    Fast, offline, no API call.
    
    Expected JSON body: { "message": "...", "lang": "en" or "fr" }
    """
    body = request.get_json()

    # Validate input
    if not body or "message" not in body:
        return jsonify({"error": "Missing 'message' field"}), 400

    message = body["message"]
    lang = body.get("lang", "en")  # default to English

    if lang not in ("en", "fr"):
        return jsonify({"error": "lang must be 'en' or 'fr'"}), 400

    answer = get_faq_answer(message, lang)

    if answer:
        return jsonify({
            "mode": "basic",
            "lang": lang,
            "answer": answer
        })
    else:
        # No FAQ match — tell the frontend to suggest advanced mode
        return jsonify({
            "mode": "basic",
            "lang": lang,
            "answer": None,
            "suggestion": "No FAQ match found. Try Advanced mode for a detailed answer."
                          if lang == "en"
                          else "Aucune correspondance trouvée. Essayez le mode Avancé pour une réponse détaillée."
        })


@app.route("/chat/advanced", methods=["POST"])
def chat_advanced():
    """
    Advanced mode endpoint — full LLM with RAG.
    Smarter, handles any question, requires API call.
    
    Expected JSON body: { "message": "...", "lang": "en" or "fr" }
    """
    body = request.get_json()

    if not body or "message" not in body:
        return jsonify({"error": "Missing 'message' field"}), 400

    message = body["message"]
    lang = body.get("lang", "en")

    if lang not in ("en", "fr"):
        return jsonify({"error": "lang must be 'en' or 'fr'"}), 400

    answer = get_llm_answer(message, lang)

    return jsonify({
        "mode": "advanced",
        "lang": lang,
        "answer": answer
    })


@app.route("/health", methods=["GET"])
def health():
    """Simple health check — useful for testing the server is running."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)