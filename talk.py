# ----- Import -----
from flask import Flask, request, jsonify
import requests
from prompt_dialogue import *

# ----- Variables -----
app = Flask(__name__)
MODEL = "llama3.2:latest"
OLLAMA_URL = "http://localhost:11434/api/generate"

# Conversation History: One list per player/NPC pair
history = {}  
@app.route("/history", methods=["GET"])

def see_history():
    return jsonify(history)

# ----- To talk to visitor -----
@app.route("/discussion", methods=["POST"])
def discussion():
    
    # Reading JSON data sent by the game
    d = request.get_json(force=True)
    pnj = d.get("pnj", "mary").lower()  # Just by default
    name = pnj.capitalize()             # Show npc name

    # Check if exchange between player and npc exist if yes .get if not create one with []
    h = history.setdefault(f"{d.get('player', 'Player')}_{pnj}", [])

    # Player message
    h.append(f"Player: {str(d.get('message', ''))[:300]}")

    # We keep only the last 10 messages
    h[:] = h[-10:]

    # Prompt
    prompt = PROMPTS.get(pnj, PROMPT1) + "\n" + "\n".join(h) + f"\n{name}:"

    try:
        # Ask LLM
        r = requests.post(OLLAMA_URL, json={"model": MODEL, "prompt": prompt, "stream": False}, timeout=60)
        r.raise_for_status() 

        # Get json answer
        answer = r.json()["response"].strip()

        # Save answer in history
        h.append(f"{name}: {answer}")
        return jsonify({"reponse": answer})
    
    # If error
    except requests.RequestException:
        return jsonify({"reponse": "Sorry, I can't respond right now."}), 503

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)