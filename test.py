import requests

BASE_URL = "http://127.0.0.1:5000"

print("Microgreens Chatbot — type 'quit' to exit")
print("Type 'advanced'/'basic' to switch mode, 'fr'/'en' to switch language\n")

mode = "basic"
lang = "en"
history = []  # conversation memory lives here

while True:
    user_input = input("You: ").strip()

    if user_input.lower() == "quit":
        break
    elif user_input.lower() in ("advanced", "basic"):
        mode = user_input.lower()
        history = []  # reset history when switching modes
        print(f"→ Switched to {mode} mode")
    elif user_input.lower() in ("fr", "en"):
        lang = user_input.lower()
        print(f"→ Switched to {lang}")
    elif user_input.lower() == "reset":
        history = []
        print("→ Conversation reset")
    else:
        if mode == "basic":
            response = requests.post(
                f"{BASE_URL}/chat/basic",
                json={"message": user_input, "lang": lang}
            ).json()
            print(f"\n→ {response.get('answer') or response.get('suggestion')}\n")

        else:
            response = requests.post(
                f"{BASE_URL}/chat/advanced",
                json={"message": user_input, "lang": lang, "history": history}
            ).json()
            print(f"\n→ {response.get('answer')}\n")
            # Update local history with what the server returned
            history = response.get("history", [])