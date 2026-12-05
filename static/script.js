
const codeDisplay = document.getElementById("codeDisplay");
const attemptsDisplay = document.getElementById("attempts");
const bestScoreDisplay = document.getElementById("bestScore");
const historyDisplay = document.getElementById("history");
const resultModal = document.getElementById("resultModal");

let currentGuess = "";
let bestScore = Number(localStorage.getItem("bestScore")) || 0;
let gameFinished = false;

bestScoreDisplay.textContent = bestScore;

// UPDATE CODE DISPLAY

function updateDisplay() {

    codeDisplay.innerHTML = "";

    for (let i = 0; i < 4; i++) {

        const span = document.createElement("span");

        span.textContent = currentGuess[i] || "-";

        codeDisplay.appendChild(span);
    }
}

// ADD DIGIT

function addDigit(digit) {

    if (gameFinished) return;

    if (currentGuess.length >= 4) return;

    if (currentGuess.includes(digit)) {

        alert("All digits must be different!");

        return;
    }

    currentGuess += digit;

    updateDisplay();
}

// DELETE DIGIT

function deleteDigit() {

    if (gameFinished) return;

    currentGuess = currentGuess.slice(0, -1);

    updateDisplay();
}

// CHECK CODE

async function checkCode() {

    if (gameFinished) return;

    if (currentGuess.length !== 4) {

        alert("Please enter all 4 digits.");

        return;
    }

    const checkButton = document.getElementById("checkButton");

    checkButton.disabled = true;

    try {

        const response = await fetch("/check-code", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                guess: currentGuess
            })
        });

        const data = await response.json();

        if (!response.ok) {

            alert(data.error || "Unable to check code.");

            checkButton.disabled = false;

            return;
        }

        attemptsDisplay.textContent =
            data.attempts + "/10";

        showHistory(data.history);

        currentGuess = "";

        updateDisplay();

        // WIN

        if (data.won) {

            gameFinished = true;

            if (data.score > bestScore) {

                bestScore = data.score;

                localStorage.setItem(
                    "bestScore",
                    bestScore
                );

                bestScoreDisplay.textContent = bestScore;
            }

            showWinResult(data);

        }

        // LOSS

        else if (data.lost) {

            gameFinished = true;

            showLossResult(data);

        }

        else {

            checkButton.disabled = false;

        }

    }

    catch (error) {

        console.error(error);

        alert("Server connection error. Please try again.");

        checkButton.disabled = false;
    }
}

// DISPLAY GUESS HISTORY

function showHistory(history) {

    historyDisplay.innerHTML = "";

    history.forEach((item, index) => {

        const div = document.createElement("div");

        div.className = "history-item";

        const title = document.createElement("strong");

        title.textContent =
            "ATTEMPT " + (index + 1) + ": " + item.guess;

        const clues = document.createElement("p");

        clues.textContent =
            "🟢 Correct position: " + item.green +
            "\n🟡 Wrong position: " + item.yellow +
            "\n⚫ Not in code: " + item.grey;

        div.appendChild(title);

        div.appendChild(clues);

        historyDisplay.appendChild(div);
    });

    historyDisplay.scrollTop = historyDisplay.scrollHeight;
}

// WIN RESULT POPUP

function showWinResult(data) {

    document.getElementById("winResult").style.display = "block";

    document.getElementById("lossResult").style.display = "none";

    document.getElementById("winSecret").textContent =
        data.secret;

    document.getElementById("winAttempts").textContent =
        data.attempts;

    document.getElementById("winScore").textContent =
        data.score;

    document.getElementById("winBest").textContent =
        bestScore;

    resultModal.style.display = "flex";
}

// LOSS RESULT POPUP

function showLossResult(data) {

    document.getElementById("winResult").style.display = "none";

    document.getElementById("lossResult").style.display = "block";

    document.getElementById("lossSecret").textContent =
        data.secret;

    document.getElementById("lossAttempts").textContent =
        data.attempts;

    document.getElementById("lossScore").textContent =
        data.score || 0;

    resultModal.style.display = "flex";
}

// CLOSE POPUP

function closeResult() {

    if (!gameFinished) return;

    resultModal.style.display = "none";
}

// NEW GAME

async function newGame() {

    const newGameButtons = document.querySelectorAll(
        ".new-game-btn, .play-again"
    );

    newGameButtons.forEach(button => {
        button.disabled = true;
    });

    try {

        const response = await fetch("/new-game", {
            method: "POST"
        });

        if (!response.ok) {

            alert("Unable to start a new game.");

            return;
        }

        currentGuess = "";

        gameFinished = false;

        updateDisplay();

        attemptsDisplay.textContent = "0/10";

        historyDisplay.innerHTML = "";

        resultModal.style.display = "none";

        document.getElementById("checkButton").disabled = false;

    }

    catch (error) {

        console.error(error);

        alert("Server connection error.");

    }

    finally {

        newGameButtons.forEach(button => {
            button.disabled = false;
        });

    }
}

// EXIT GAME

function exitGame() {

    if (confirm("Are you sure you want to exit the game?")) {

        window.location.href = "about:blank";
    }
}

// KEYBOARD SUPPORT

document.addEventListener("keydown", function(event) {

    if (event.key >= "0" && event.key <= "9") {

        addDigit(event.key);
    }

    if (event.key === "Backspace") {

        deleteDigit();
    }

    if (event.key === "Enter") {

        checkCode();
    }

    if (event.key === "Escape" && gameFinished) {

        closeResult();
    }
});

// INITIAL DISPLAY

updateDisplay();
