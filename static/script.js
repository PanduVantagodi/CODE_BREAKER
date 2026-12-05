const codeDisplay = document.getElementById("codeDisplay");
const attemptsDisplay = document.getElementById("attempts");
const bestScoreDisplay = document.getElementById("bestScore");
const historyDisplay = document.getElementById("history");
const resultModal = document.getElementById("resultModal");

let currentGuess = "";
let bestScore = Number(localStorage.getItem("bestScore")) || 0;

bestScoreDisplay.textContent = bestScore;

function updateDisplay() {
    codeDisplay.innerHTML = "";

    for (let i = 0; i < 4; i++) {
        const span = document.createElement("span");
        span.textContent = currentGuess[i] || "-";
        codeDisplay.appendChild(span);
    }
}

function addDigit(digit) {
    if (currentGuess.length >= 4) return;

    if (currentGuess.includes(digit)) {
        alert("You cannot use the same digit twice!");
        return;
    }

    currentGuess += digit;
    updateDisplay();
}

function deleteDigit() {
    currentGuess = currentGuess.slice(0, -1);
    updateDisplay();
}

async function checkCode() {
    if (currentGuess.length !== 4) {
        alert("Please enter all 4 digits.");
        return;
    }

    try {
        const response = await fetch("/check-code", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ guess: currentGuess })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || "Unable to check code.");
            return;
        }

        attemptsDisplay.textContent = data.attempts + "/10";

        showHistory(data.history);

        currentGuess = "";
        updateDisplay();

        if (data.won) {
            if (data.score > bestScore) {
                bestScore = data.score;
                localStorage.setItem("bestScore", bestScore);
                bestScoreDisplay.textContent = bestScore;
            }

            showResult(
                "🎉 CONGRATULATIONS!",
                "You cracked the secret code! Your score: " + data.score
            );

        } else if (data.lost) {
            showResult(
                "GAME OVER!",
                "The secret code was: " + data.secret
            );
        }

    } catch (error) {
        console.error(error);
        alert("Server connection error. Please try again.");
    }
}

function showHistory(history) {
    historyDisplay.innerHTML = "";

    history.forEach((item, index) => {
        const div = document.createElement("div");
        div.className = "history-item";

        const title = document.createElement("strong");
        title.textContent = "GUESS " + (index + 1) + ": " + item.guess;

        const clues = document.createElement("p");
        clues.textContent =
            "🟢 Correct Position: " + item.green +
            " | 🟡 Wrong Position: " + item.yellow +
            " | ⚫ Not in Code: " + item.grey;

        div.appendChild(title);
        div.appendChild(clues);

        historyDisplay.appendChild(div);
    });
}

function showResult(title, message) {
    document.getElementById("resultTitle").textContent = title;
    document.getElementById("resultMessage").textContent = message;

    resultModal.style.display = "flex";
    document.getElementById("checkButton").disabled = true;
}

async function newGame() {
    try {
        const response = await fetch("/new-game", {
            method: "POST"
        });

        if (!response.ok) {
            alert("Could not start a new game.");
            return;
        }

        currentGuess = "";
        updateDisplay();

        attemptsDisplay.textContent = "0/10";
        historyDisplay.innerHTML = "";

        resultModal.style.display = "none";
        document.getElementById("checkButton").disabled = false;

    } catch (error) {
        console.error(error);
        alert("Server connection error.");
    }
}

function exitGame() {
    if (confirm("Are you sure you want to exit the game?")) {
        window.location.href = "about:blank";
    }
}

document.addEventListener("keydown", function(event) {
    if (/^[0-9]$/.test(event.key)) {
        addDigit(event.key);
    }

    if (event.key === "Backspace") {
        deleteDigit();
    }

    if (event.key === "Enter") {
        checkCode();
    }
});

updateDisplay();