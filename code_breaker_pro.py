import tkinter as tk
from tkinter import messagebox
import random
import json
import os

# ==========================================
# GAME SETTINGS
# ==========================================

CODE_LENGTH = 4
MAX_ATTEMPTS = 10
SCORE_FILE = "code_breaker_score.json"

BG = "#080d1b"
PANEL = "#111c32"
CYAN = "#00d9ed"
GREEN = "#00e6a0"
YELLOW = "#ffd43b"
RED = "#ff4164"
WHITE = "#ffffff"
GREY = "#9aa4b5"


# ==========================================
# SOUND EFFECTS
# ==========================================

try:
    import winsound

    def play_sound(sound_type):
        if sound_type == "click":
            winsound.Beep(700, 70)

        elif sound_type == "win":
            winsound.Beep(900, 150)
            winsound.Beep(1100, 150)
            winsound.Beep(1400, 250)

        elif sound_type == "lose":
            winsound.Beep(500, 150)
            winsound.Beep(350, 300)

except ImportError:

    def play_sound(sound_type):
        pass


# ==========================================
# SCORE MANAGEMENT
# ==========================================

def load_best_score():
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, "r") as file:
                data = json.load(file)
                return data.get("best_score", 0)
        except (json.JSONDecodeError, OSError):
            return 0

    return 0


def save_best_score(score):
    try:
        with open(SCORE_FILE, "w") as file:
            json.dump({"best_score": score}, file)
    except OSError:
        pass


# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("CODE BREAKER")
root.configure(bg=BG)
root.attributes("-fullscreen", True)
root.minsize(850, 600)

root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(2, weight=1)

best_score = load_best_score()

attempts = 0
secret_code = []
current_guess = []
game_over = False


# ==========================================
# HEADER
# ==========================================

header = tk.Frame(root, bg=BG)
header.grid(row=0, column=0, sticky="ew", pady=(8, 0))

tk.Label(
    header,
    text="🔐 CODE BREAKER",
    font=("Arial", 34, "bold"),
    fg=CYAN,
    bg=BG
).pack(pady=(0, 4))

tk.Label(
    header,
    text="CRACK THE SECRET CODE",
    font=("Arial", 15, "bold"),
    fg=WHITE,
    bg=BG
).pack()


# ==========================================
# SCORE DISPLAY
# ==========================================

status_frame = tk.Frame(root, bg=BG)
status_frame.grid(row=1, column=0, sticky="ew", pady=8)

status_frame.grid_columnconfigure(0, weight=1)
status_frame.grid_columnconfigure(1, weight=1)

attempt_label = tk.Label(
    status_frame,
    text="ATTEMPTS: 0/10",
    font=("Arial", 17, "bold"),
    fg=GREEN,
    bg=BG
)
attempt_label.grid(row=0, column=0)

best_label = tk.Label(
    status_frame,
    text=f"BEST SCORE: {best_score}",
    font=("Arial", 17, "bold"),
    fg=CYAN,
    bg=BG
)
best_label.grid(row=0, column=1)


# ==========================================
# MAIN GAME AREA
# ==========================================

main_frame = tk.Frame(root, bg=BG)

main_frame.grid(
    row=2,
    column=0,
    sticky="nsew",
    padx=17,
    pady=8
)

for col in range(3):
    main_frame.grid_columnconfigure(
        col,
        weight=1,
        uniform="panels"
    )

main_frame.grid_rowconfigure(0, weight=1)


# ==========================================
# LEFT PANEL - HOW TO PLAY
# ==========================================

left_panel = tk.Frame(
    main_frame,
    bg=PANEL,
    padx=20,
    pady=15
)

left_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 18)
)

tk.Label(
    left_panel,
    text="HOW TO PLAY",
    font=("Arial", 20, "bold"),
    fg=CYAN,
    bg=PANEL
).pack(pady=(8, 20))

instructions = [
    "1. Guess the secret 4-digit code.",
    "2. All digits must be different.",
    "3. You have 10 attempts.",
    "",
    "🟢 Correct digit and position",
    "",
    "🟡 Correct digit, wrong position",
    "",
    "⚪ Digit not in the code",
    "",
    "4. Crack the code to win!"
]

for instruction in instructions:
    tk.Label(
        left_panel,
        text=instruction,
        font=("Arial", 12),
        fg=WHITE,
        bg=PANEL,
        anchor="w",
        justify="left",
        wraplength=350
    ).pack(fill="x", pady=7)


# ==========================================
# CENTRE PANEL
# ==========================================

center_panel = tk.Frame(
    main_frame,
    bg=BG,
    padx=12,
    pady=10
)

center_panel.grid(
    row=0,
    column=1,
    sticky="nsew"
)

center_panel.grid_columnconfigure(0, weight=1)


# ==========================================
# GUESS DISPLAY
# ==========================================

guess_display = tk.Frame(
    center_panel,
    bg=PANEL,
    height=90
)

guess_display.grid(
    row=0,
    column=0,
    sticky="ew",
    pady=(5, 15)
)

guess_display.grid_propagate(False)

digit_labels = []

for i in range(CODE_LENGTH):

    label = tk.Label(
        guess_display,
        text="_",
        font=("Arial", 30, "bold"),
        fg=CYAN,
        bg=PANEL,
        width=3
    )

    label.pack(
        side="left",
        expand=True,
        pady=15
    )

    digit_labels.append(label)


tk.Label(
    center_panel,
    text="ENTER YOUR SECRET CODE GUESS!",
    font=("Arial", 14, "bold"),
    fg=WHITE,
    bg=BG
).grid(row=1, column=0, pady=(5, 15))


# ==========================================
# KEYPAD
# ==========================================

keypad = tk.Frame(center_panel, bg=BG)
keypad.grid(row=2, column=0)

for column in range(3):
    keypad.grid_columnconfigure(column, weight=1)


def update_guess_display():

    for i in range(CODE_LENGTH):

        if i < len(current_guess):
            digit_labels[i].config(text=current_guess[i])
        else:
            digit_labels[i].config(text="_")


def add_digit(digit):

    if game_over:
        return

    if len(current_guess) >= CODE_LENGTH:
        return

    if digit in current_guess:
        return

    current_guess.append(digit)

    update_guess_display()
    play_sound("click")


def delete_digit():

    if game_over:
        return

    if current_guess:
        current_guess.pop()

        update_guess_display()
        play_sound("click")


# NUMBER BUTTONS

for number in range(10):

    row = number // 3
    column = number % 3

    if number == 9:
        row = 3
        column = 1

    button = tk.Button(
        keypad,
        text=str(number),
        font=("Arial", 19, "bold"),
        bg=PANEL,
        fg=CYAN,
        activebackground=CYAN,
        activeforeground=BG,
        width=5,
        height=1,
        relief="solid",
        bd=1,
        cursor="hand2",
        command=lambda n=str(number): add_digit(n)
    )

    button.grid(
        row=row,
        column=column,
        padx=5,
        pady=5,
        ipadx=3,
        ipady=3
    )


# ==========================================
# RESULT SCREEN HELPERS
# ==========================================

def restart_from_popup(popup):

    popup.destroy()
    new_game()


def close_result_popup(popup):

    popup.destroy()


def create_result_popup(title):

    popup = tk.Toplevel(root)
    popup.title(title)
    popup.configure(bg=BG)
    popup.resizable(False, False)

    width = 560
    height = 470

    popup.update_idletasks()

    x = (popup.winfo_screenwidth() - width) // 2
    y = (popup.winfo_screenheight() - height) // 2

    popup.geometry(f"{width}x{height}+{x}+{y}")

    popup.transient(root)
    popup.grab_set()

    return popup


# ==========================================
# BEAUTIFUL WIN SCREEN
# ==========================================

def show_win_popup(score):

    popup = create_result_popup("YOU WIN!")

    tk.Label(
        popup,
        text="🏆",
        font=("Arial", 58),
        bg=BG,
        fg=YELLOW
    ).pack(pady=(10, 0))

    tk.Label(
        popup,
        text="CONGRATULATIONS!",
        font=("Arial", 27, "bold"),
        fg=GREEN,
        bg=BG
    ).pack(pady=4)

    tk.Label(
        popup,
        text="YOU CRACKED THE SECRET CODE!",
        font=("Arial", 14, "bold"),
        fg=CYAN,
        bg=BG
    ).pack(pady=5)

    tk.Label(
        popup,
        text="✦  ✦  ✦  VICTORY  ✦  ✦  ✦",
        font=("Arial", 13, "bold"),
        fg=YELLOW,
        bg=BG
    ).pack(pady=8)

    score_panel = tk.Frame(
        popup,
        bg=PANEL,
        padx=25,
        pady=15,
        highlightbackground=CYAN,
        highlightthickness=2
    )

    score_panel.pack(
        fill="x",
        padx=35,
        pady=12
    )

    tk.Label(
        score_panel,
        text=f"🔐 SECRET CODE: {'  '.join(secret_code)}",
        font=("Arial", 17, "bold"),
        fg=CYAN,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        score_panel,
        text=f"🎯 ATTEMPTS USED: {attempts}/{MAX_ATTEMPTS}",
        font=("Arial", 14, "bold"),
        fg=WHITE,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        score_panel,
        text=f"⭐ YOUR SCORE: {score}",
        font=("Arial", 19, "bold"),
        fg=YELLOW,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        score_panel,
        text=f"🏆 BEST SCORE: {best_score}",
        font=("Arial", 15, "bold"),
        fg=GREEN,
        bg=PANEL
    ).pack(pady=5)

    button_frame = tk.Frame(popup, bg=BG)
    button_frame.pack(pady=12)

    tk.Button(
        button_frame,
        text="🔄 PLAY AGAIN",
        font=("Arial", 12, "bold"),
        bg=GREEN,
        fg=BG,
        width=17,
        height=2,
        cursor="hand2",
        command=lambda: restart_from_popup(popup)
    ).pack(side="left", padx=8)

    tk.Button(
        button_frame,
        text="✖ EXIT GAME",
        font=("Arial", 12, "bold"),
        bg=RED,
        fg=WHITE,
        width=15,
        height=2,
        cursor="hand2",
        command=root.destroy
    ).pack(side="left", padx=8)

    popup.protocol(
        "WM_DELETE_WINDOW",
        lambda: close_result_popup(popup)
    )


# ==========================================
# BEAUTIFUL GAME OVER SCREEN
# ==========================================

def show_game_over_popup():

    popup = create_result_popup("GAME OVER")

    tk.Label(
        popup,
        text="💔",
        font=("Arial", 58),
        bg=BG,
        fg=RED
    ).pack(pady=(10, 0))

    tk.Label(
        popup,
        text="GAME OVER!",
        font=("Arial", 30, "bold"),
        fg=RED,
        bg=BG
    ).pack(pady=4)

    tk.Label(
        popup,
        text="BETTER LUCK NEXT TIME!",
        font=("Arial", 14, "bold"),
        fg=CYAN,
        bg=BG
    ).pack(pady=5)

    tk.Label(
        popup,
        text="✦  ✦  ✦  TRY AGAIN  ✦  ✦  ✦",
        font=("Arial", 13, "bold"),
        fg=YELLOW,
        bg=BG
    ).pack(pady=8)

    result_panel = tk.Frame(
        popup,
        bg=PANEL,
        padx=25,
        pady=15,
        highlightbackground=RED,
        highlightthickness=2
    )

    result_panel.pack(
        fill="x",
        padx=35,
        pady=12
    )

    tk.Label(
        result_panel,
        text="🔐 THE SECRET CODE WAS",
        font=("Arial", 14, "bold"),
        fg=WHITE,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        result_panel,
        text="  ".join(secret_code),
        font=("Arial", 30, "bold"),
        fg=CYAN,
        bg=PANEL
    ).pack(pady=8)

    tk.Label(
        result_panel,
        text=f"🎯 ATTEMPTS USED: {attempts}/{MAX_ATTEMPTS}",
        font=("Arial", 14, "bold"),
        fg=WHITE,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        result_panel,
        text="⭐ YOUR SCORE: 0",
        font=("Arial", 17, "bold"),
        fg=YELLOW,
        bg=PANEL
    ).pack(pady=5)

    tk.Label(
        result_panel,
        text=f"🏆 BEST SCORE: {best_score}",
        font=("Arial", 15, "bold"),
        fg=GREEN,
        bg=PANEL
    ).pack(pady=5)

    button_frame = tk.Frame(popup, bg=BG)
    button_frame.pack(pady=12)

    tk.Button(
        button_frame,
        text="🔄 TRY AGAIN",
        font=("Arial", 12, "bold"),
        bg=GREEN,
        fg=BG,
        width=17,
        height=2,
        cursor="hand2",
        command=lambda: restart_from_popup(popup)
    ).pack(side="left", padx=8)

    tk.Button(
        button_frame,
        text="✖ EXIT GAME",
        font=("Arial", 12, "bold"),
        bg=RED,
        fg=WHITE,
        width=15,
        height=2,
        cursor="hand2",
        command=root.destroy
    ).pack(side="left", padx=8)

    popup.protocol(
        "WM_DELETE_WINDOW",
        lambda: close_result_popup(popup)
    )


# ==========================================
# CHECK CODE
# ==========================================

def check_code():

    global attempts
    global current_guess
    global game_over
    global best_score

    if game_over:
        return

    if len(current_guess) != CODE_LENGTH:

        messagebox.showwarning(
            "INCOMPLETE GUESS",
            "Please enter all 4 digits!"
        )

        return

    guess = current_guess.copy()

    attempts += 1

    correct_position = 0
    correct_digit = 0

    for i in range(CODE_LENGTH):

        if guess[i] == secret_code[i]:
            correct_position += 1

        elif guess[i] in secret_code:
            correct_digit += 1

    missing = CODE_LENGTH - correct_position - correct_digit

    attempt_label.config(
        text=f"ATTEMPTS: {attempts}/{MAX_ATTEMPTS}"
    )

    # GUESS HISTORY

    history_text.config(state="normal")

    history_text.insert(
        "end",
        f"ATTEMPT {attempts}: {' '.join(guess)}\n",
        "green"
    )

    history_text.insert(
        "end",
        f"🟢 Correct position: {correct_position}\n",
        "green"
    )

    history_text.insert(
        "end",
        f"🟡 Wrong position: {correct_digit}\n",
        "yellow"
    )

    history_text.insert(
        "end",
        f"⚪ Not in code: {missing}\n\n",
        "grey"
    )

    history_text.config(state="disabled")
    history_text.see("end")

    play_sound("click")

    # WIN CONDITION

    if correct_position == CODE_LENGTH:

        game_over = True

        score = (MAX_ATTEMPTS - attempts + 1) * 100

        if score > best_score:

            best_score = score

            save_best_score(best_score)

            best_label.config(
                text=f"BEST SCORE: {best_score}"
            )

        play_sound("win")

        show_win_popup(score)

        return

    # GAME OVER CONDITION

    if attempts >= MAX_ATTEMPTS:

        game_over = True

        play_sound("lose")

        show_game_over_popup()

        return

    current_guess = []

    update_guess_display()


# ==========================================
# ACTION BUTTONS
# ==========================================

action_frame = tk.Frame(center_panel, bg=BG)

action_frame.grid(
    row=3,
    column=0,
    pady=12
)

delete_button = tk.Button(
    action_frame,
    text="⌫ DELETE",
    font=("Arial", 12, "bold"),
    bg=RED,
    fg=WHITE,
    width=13,
    height=2,
    cursor="hand2",
    command=delete_digit
)

delete_button.pack(side="left", padx=8)

check_button = tk.Button(
    action_frame,
    text="✓ CHECK CODE",
    font=("Arial", 12, "bold"),
    bg=GREEN,
    fg=BG,
    width=15,
    height=2,
    cursor="hand2",
    command=check_code
)

check_button.pack(side="left", padx=8)


# ==========================================
# RIGHT PANEL - GUESS HISTORY
# ==========================================

right_panel = tk.Frame(
    main_frame,
    bg=PANEL,
    padx=15,
    pady=15
)

right_panel.grid(
    row=0,
    column=2,
    sticky="nsew",
    padx=(18, 0)
)

tk.Label(
    right_panel,
    text="GUESS HISTORY",
    font=("Arial", 20, "bold"),
    fg=CYAN,
    bg=PANEL
).pack(pady=(5, 15))

history_frame = tk.Frame(right_panel, bg=PANEL)
history_frame.pack(fill="both", expand=True)

history_scroll = tk.Scrollbar(history_frame)
history_scroll.pack(side="right", fill="y")

history_text = tk.Text(
    history_frame,
    bg=PANEL,
    fg=WHITE,
    font=("Arial", 12),
    relief="flat",
    wrap="word",
    yscrollcommand=history_scroll.set,
    state="disabled"
)

history_text.pack(side="left", fill="both", expand=True)

history_scroll.config(command=history_text.yview)

history_text.tag_configure("green", foreground=GREEN)
history_text.tag_configure("yellow", foreground=YELLOW)
history_text.tag_configure("grey", foreground=GREY)


# ==========================================
# NEW GAME
# ==========================================

def new_game():

    global attempts
    global secret_code
    global current_guess
    global game_over

    play_sound("click")

    attempts = 0
    current_guess = []
    game_over = False

    secret_code = random.sample(
        "0123456789",
        CODE_LENGTH
    )

    attempt_label.config(
        text="ATTEMPTS: 0/10"
    )

    update_guess_display()

    history_text.config(state="normal")
    history_text.delete("1.0", "end")
    history_text.config(state="disabled")


# ==========================================
# EXIT GAME
# ==========================================

def exit_game():

    answer = messagebox.askyesno(
        "EXIT GAME",
        "Are you sure you want to exit Code Breaker?"
    )

    if answer:
        root.destroy()


# ==========================================
# MAIN SCREEN BOTTOM BUTTONS
# ==========================================

footer = tk.Frame(
    root,
    bg=BG,
    height=75
)

footer.grid(
    row=3,
    column=0,
    sticky="ew",
    padx=10,
    pady=(0, 5)
)

footer.grid_propagate(False)

footer_buttons = tk.Frame(footer, bg=BG)
footer_buttons.pack(expand=True)

tk.Button(
    footer_buttons,
    text="🔄 NEW GAME",
    font=("Arial", 14, "bold"),
    bg=CYAN,
    fg=BG,
    width=19,
    height=1,
    cursor="hand2",
    command=new_game
).pack(side="left", padx=12, pady=5)

tk.Button(
    footer_buttons,
    text="✖ EXIT GAME",
    font=("Arial", 14, "bold"),
    bg=RED,
    fg=WHITE,
    width=19,
    height=1,
    cursor="hand2",
    command=exit_game
).pack(side="left", padx=12, pady=5)


# ==========================================
# KEYBOARD CONTROLS
# ==========================================

def keyboard_input(event):

    if game_over:
        return

    if event.char and event.char in "0123456789":
        add_digit(event.char)

    elif event.keysym == "BackSpace":
        delete_digit()

    elif event.keysym == "Return":
        check_code()


def toggle_fullscreen(event=None):

    current = root.attributes("-fullscreen")

    root.attributes(
        "-fullscreen",
        not current
    )


def leave_fullscreen(event=None):

    root.attributes("-fullscreen", False)


root.bind("<Key>", keyboard_input)
root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", leave_fullscreen)


# ==========================================
# START GAME
# ==========================================

new_game()

root.mainloop()