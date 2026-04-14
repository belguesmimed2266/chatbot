from flask import Flask, request, jsonify
from faq import get_faq_answer
from llm import get_llm_answer

app = Flask(__name__)


@app.route("/chat/basic", methods=["POST"])
def chat_basic():
    body = request.get_json()
    if not body or "message" not in body:
        return jsonify({"error": "Missing 'message' field"}), 400

    message = body["message"]
    lang = body.get("lang", "en")

    answer = get_faq_answer(message, lang)

    if answer:
        return jsonify({"mode": "basic", "lang": lang, "answer": answer})
    else:
        return jsonify({
            "mode": "basic",
            "lang": lang,
            "answer": None,
            "suggestion": "No FAQ match. Try Advanced mode."
                          if lang == "en"
                          else "Aucune correspondance. Essayez le mode Avancé."
        })


@app.route("/chat/advanced", methods=["POST"])
def chat_advanced():
    body = request.get_json()
    if not body or "message" not in body:
        return jsonify({"error": "Missing 'message' field"}), 400

    message = body["message"]
    lang = body.get("lang", "en")

    # History comes from the client — it's their job to store and send it
    # This keeps the server stateless (important for scaling)
    history = body.get("history", [])

    answer, updated_history = get_llm_answer(message, history, lang)

    return jsonify({
        "mode": "advanced",
        "lang": lang,
        "answer": answer,
        "history": updated_history  # send it back so the client can store it
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)