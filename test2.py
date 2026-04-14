import requests

BASE_URL = "http://127.0.0.1:5000"

def chat(message, mode="basic", lang="en"):
    response = requests.post(
        f"{BASE_URL}/chat/{mode}",
        json={"message": message, "lang": lang}
    )
    data = response.json()
    print(f"\n→ {data.get('answer') or data.get('suggestion')}")

# Simple terminal chat
print("Microgreens Chatbot — type 'quit' to exit")
print("Commands: type 'advanced' or 'basic' to switch mode, 'fr' or 'en' to switch language\n")

mode = "basic"
lang = "en"

while True:
    user_input = input("You: ").strip()
    
    if user_input.lower() == "quit":
        break
    elif user_input.lower() in ("advanced", "basic"):
        mode = user_input.lower()
        print(f"→ Switched to {mode} mode")
    elif user_input.lower() in ("fr", "en"):
        lang = user_input.lower()
        print(f"→ Switched to {lang}")
    else:
        chat(user_input, mode, lang)