
from flask import Flask, render_template, request, jsonify, session
import random
import os

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "code-breaker-development-secret"
)

MAX_ATTEMPTS = 10
CODE_LENGTH = 4

def start_new_game():
    session["secret"] = random.sample(
        "0123456789",
        CODE_LENGTH
    )
    session["attempts"] = 0
    session["history"] = []
    session["game_over"] = False

@app.route("/")
def home():
    if "secret" not in session:
        start_new_game()

    return render_template("index.html")

@app.route("/new-game", methods=["POST"])
def new_game():
    start_new_game()
    return jsonify({"success": True})

@app.route("/check-code", methods=["POST"])
def check_code():

    if session.get("game_over"):
        return jsonify({
            "error": "Game is over. Start a new game."
        }), 400

    data = request.get_json(silent=True) or {}
    guess = str(data.get("guess", ""))

    if (
        len(guess) != CODE_LENGTH
        or not guess.isdigit()
    ):
        return jsonify({
            "error": "Enter exactly 4 digits."
        }), 400

    if len(set(guess)) != CODE_LENGTH:
        return jsonify({
            "error": "All digits must be different."
        }), 400

    secret = session["secret"]

    green = 0
    yellow = 0
    grey = 0

    for i in range(CODE_LENGTH):

        if guess[i] == secret[i]:
            green += 1

        elif guess[i] in secret:
            yellow += 1

        else:
            grey += 1

    session["attempts"] += 1
    attempt_number = session["attempts"]

    history_item = {
        "guess": guess,
        "green": green,
        "yellow": yellow,
        "grey": grey
    }

    history = session.get("history", [])
    history.append(history_item)
    session["history"] = history

    won = green == CODE_LENGTH

    lost = (
        attempt_number >= MAX_ATTEMPTS
        and not won
    )

    score = 0

    if won:
        score = (
            MAX_ATTEMPTS - attempt_number + 1
        ) * 100

    if won or lost:
        session["game_over"] = True

    return jsonify({
        "success": True,
        "green": green,
        "yellow": yellow,
        "grey": grey,
        "attempts": attempt_number,
        "remaining": MAX_ATTEMPTS - attempt_number,
        "history": history,
        "won": won,
        "lost": lost,
        "score": score,

        # Return secret after either winning or losing
        "secret": (
            "".join(secret) if won or lost else None
        )
    })

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )