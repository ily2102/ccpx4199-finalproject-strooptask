import pandas as pd
import re
from datetime import datetime
from pathlib import Path

from psychopy.gui import Dlg, DlgFromDict
from psychopy.visual import Window, TextStim
from psychopy.core import Clock, quit, wait
from psychopy.hardware.keyboard import Keyboard
from psychopy.monitors import Monitor

# Task settings
PRACTICE_TRIALS = 4
MAIN_TRIALS = 10
FIXATION_TIME = 0.4
FEEDBACK_TIME = 0.6
MAX_RESPONSE_TIME = 3.0
LEFT_RESPONSE_KEY = "f"
RIGHT_RESPONSE_KEY = "j"
CONTINUE_KEY = "space"
ESCAPE_KEY = "escape"

project_folder = Path(__file__).resolve().parents[1]
conditions_file = project_folder / "experiment" / "conditions.csv"
data_folder = project_folder / "data"

### PARTICIPANT DIALOG ###
exp_info = {"participant_code (not a name)": "", "session": "001"}
dlg = DlgFromDict(exp_info, title="Color-Word Stroop Task")
if not dlg.OK:
    quit()

# Use a code, not a name or other identifying information.
participant = re.sub(r"[^A-Za-z0-9_-]", "", exp_info["participant_code (not a name)"])
session = re.sub(r"[^A-Za-z0-9_-]", "", exp_info["session"])
if not participant or not session:
    error_dialog = Dlg(title="Missing information")
    error_dialog.addText("Enter a participant ID and session number, then start again.")
    error_dialog.show()
    quit()

# IDs ending in an odd number get the reversed key mapping.
reverse_keys = participant[-1].isdigit() and int(participant[-1]) % 2 == 1
red_key, green_key = (RIGHT_RESPONSE_KEY, LEFT_RESPONSE_KEY) if reverse_keys else (
    LEFT_RESPONSE_KEY, RIGHT_RESPONSE_KEY
)

### WINDOW AND KEYBOARD ###
# Set basic monitor details so PsychoPy does not create a temporary monitor.
monitor = Monitor("StroopTaskMonitor", width=53.0, distance=60.0)
monitor.setSizePix((1200, 800))
win = Window(size=(1200, 800), fullscr=False, monitor=monitor,
             color=(0, 0, 0), units="height")
kb = Keyboard()
clock = Clock()

### DATA FILE ###
data_folder.mkdir(exist_ok=True)
time_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = data_folder / f"sub-{participant}_session-{session}_{time_stamp}.csv"
trial_data = []


def save_and_exit(message):
    """Save completed trials, close the window, and show an exit dialog."""
    if trial_data:
        pd.DataFrame(trial_data).to_csv(filename, index=False)
    win.close()
    exit_dialog = Dlg(title="Color-Word Stroop Task")
    exit_dialog.addText(message)
    exit_dialog.show()
    quit()

### WELCOME AND INSTRUCTIONS ###
welcome = TextStim(win, "Welcome to the Stroop Task!", height=0.07, color="white")
welcome.draw()
win.flip()
wait(1)

instructions = TextStim(
    win,
    text=f"Name the ink color as quickly and accurately as you can.\n\n"
         f"Press {red_key.upper()} for red ink and {green_key.upper()} for green ink.\n\n"
         f"First, you will do {PRACTICE_TRIALS} practice trials with feedback.\n"
         "Press SPACE to begin, or ESCAPE to stop early.",
    height=0.055, color="white", wrapWidth=1.5,
)
instructions.draw()
win.flip()
while True:
    keys = kb.getKeys([CONTINUE_KEY, ESCAPE_KEY], waitRelease=False)
    if keys:
        if keys[0].name == "escape":
            save_and_exit("You exited before the task started. No trial data were collected.")
        break

### CONDITION FILE AND TRIAL ORDER ###
conditions = pd.read_csv(conditions_file)
conditions["correct_key"] = conditions["ink_color"].apply(
    lambda color: red_key if color == "red" else green_key
)
conditions = conditions.sample(frac=1).reset_index(drop=True)
practice = conditions.iloc[:PRACTICE_TRIALS]
main_trials = conditions.iloc[PRACTICE_TRIALS:PRACTICE_TRIALS + MAIN_TRIALS]

fixation = TextStim(win, "+", height=0.08, color="white")
feedback = TextStim(win, height=0.06, color="white")
word_stim = TextStim(win, height=0.12, color="white")

### TRIAL LOOP ###
trial_number = 0
for block_name, block_trials in (("practice", practice), ("main", main_trials)):
    if block_name == "main":
        main_instructions = TextStim(
            win, f"Practice is over. The main task has {MAIN_TRIALS} trials.\n\n"
                 "Press SPACE to start, or ESCAPE to exit.",
            height=0.055, color="white",
        )
        main_instructions.draw()
        win.flip()
        while True:
            keys = kb.getKeys([CONTINUE_KEY, ESCAPE_KEY], waitRelease=False)
            if keys:
                if keys[0].name == "escape":
                    save_and_exit("You exited early. Your data so far have been saved.")
                break

    for _, trial in block_trials.iterrows():
        trial_number += 1

        # Show a fixation cross before the word.
        clock.reset()
        while clock.getTime() < FIXATION_TIME:
            keys = kb.getKeys([ESCAPE_KEY], waitRelease=False)
            if keys:
                save_and_exit("You exited early. Your data so far have been saved.")
            fixation.draw()
            win.flip()

        # Show the word and wait for a response or the time limit.
        color = (1, -1, -1) if trial["ink_color"] == "red" else (-1, 1, -1)
        word_stim.text = trial["word"]
        word_stim.color = color
        kb.clearEvents()
        kb.clock.reset()
        word_stim.draw()
        win.flip()

        response = None
        reaction_time = None
        while kb.clock.getTime() < MAX_RESPONSE_TIME and response is None:
            keys = kb.getKeys([LEFT_RESPONSE_KEY, RIGHT_RESPONSE_KEY, ESCAPE_KEY],
                              waitRelease=False)
            if keys:
                if keys[0].name == "escape":
                    save_and_exit("You exited early. Your data so far have been saved.")
                response = keys[0].name
                reaction_time = keys[0].rt

        correct = int(response == trial["correct_key"])
        trial_data.append({
            "participant_id": participant,
            "session": session,
            "trial_index": trial_number,
            "block": block_name,
            "condition": trial["condition"],
            "word": trial["word"],
            "ink_color": trial["ink_color"],
            "response_key": response or "",
            "correct": correct,
            "rt_s": reaction_time,
            "missed": int(response is None),
        })
        # Save after each trial to keep responses already collected.
        pd.DataFrame(trial_data).to_csv(filename, index=False)

        if block_name == "practice":
            feedback.text = "Correct" if correct else "Try to name the ink color"
            feedback.draw()
            win.flip()
            wait(FEEDBACK_TIME)
            keys = kb.getKeys([ESCAPE_KEY], waitRelease=False)
            if keys:
                save_and_exit("You exited early. Your data so far have been saved.")

### END SCREEN ###
end_text = TextStim(win, "Task complete! Press SPACE to finish or ESCAPE to exit.",
                    height=0.06, color="white")
end_text.draw()
win.flip()
while True:
    keys = kb.getKeys([CONTINUE_KEY, ESCAPE_KEY], waitRelease=False)
    if keys:
        if keys[0].name == "escape":
            save_and_exit("You exited at the end. Your data have been saved.")
        break

save_and_exit("Task complete. Your data have been saved.")
