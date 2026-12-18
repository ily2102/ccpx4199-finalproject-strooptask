# Color-Word Stroop Task

This is a short PsychoPy task about the Stroop effect. Participants are instructed to identify the ink color as quickly and accurately as possible while ignoring the meaning of the word. The experiment includes two conditions: congruent and incongruent trials. During congruent trials, the meaning of the word matches the ink color (e.g., the word "RED" displayed in red ink). During incongruent trials, the meaning of the word conflicts with the ink color (e.g., the word "RED" displayed in green ink). Participants respond using designated keyboard keys corresponding to each ink color. The task begins with a practice block in which participants receive feedback about their accuracy, followed by the main experimental block. Participants name the ink color of the words RED and GREEN. The task saves trial data as a CSV file, and the analysis script makes a summary table and two figures.

## Background

In the Stroop task, people are often slower to name a word's ink color when the word itself names a different color. It occurs when an individual experiences difficulty identifying the ink color of a word because the meaning of the word conflicts with the color in which it is presented. Stroop used this task to study interference in 1935. MacLeod later reviewed the research on the effect (Stroop, 1935; MacLeod, 1991).

## Hypothesis

Participants will demonstrate slower reaction times and lower accuracy on incongruent trials compared to congruent trials because incongruent stimuli require greater inhibitory control to suppress the automatic tendency to read the presented word.

## Task design

The conditions file has 10 main trials: five congruent and five incongruent. There are four practice trials before the main task. Trial order is shuffled for each run. A participant code ending in an odd digit gets the opposite key mapping. Use codes with both odd and even endings to counterbalance the keys across participants.

Each trial shows a plus sign for 0.4 seconds, then a color word for up to 3 seconds or until a response. Practice feedback stays on screen for 0.6 seconds. Press SPACE on instruction screens; press ESCAPE to exit. Responses are saved after every trial. An exit dialog confirms when the task ends or is stopped.

| Ink color | Usual mapping | Reversed mapping |
| --- | --- | --- |
| Red | F | J |
| Green | J | F |

## Installation

The run log shows PsychoPy 2026.2.3. Use Python 3.10 or later, pandas 2.0 or later, and matplotlib 3.7 or later. Install the packages listed in `requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`. See the [PsychoPy installation guide](https://www.psychopy.org/download.html) if PsychoPy needs extra setup on your computer.

## Run the task

From this folder, run:

```bash
python experiment/stroop_task.py
```

Enter a participant code and session number in the dialog. Do not enter names or other identifying information. Each run creates a CSV file in `data/`.

PsychoPy may also print a warning that Git is unavailable for Pavlovia. This task does not use Pavlovia, so that warning does not stop the experiment.

## Data columns

| Column | Meaning |
| --- | --- |
| `participant_id` | Participant code from the dialog. |
| `session` | Session number from the dialog. |
| `trial_index` | Trial number, including practice trials. |
| `block` | `practice` or `main`. |
| `condition` | `congruent` or `incongruent`. |
| `word` | Word shown: RED or GREEN. |
| `ink_color` | Color the word was printed in. |
| `response_key` | F or J; blank if there was no response. |
| `correct` | 1 for a correct response and 0 otherwise. |
| `rt_s` | Response time in seconds; blank if there was no response. |
| `missed` | 1 if no key was pressed within 3 seconds, otherwise 0. |

## Analyze the data

After collecting data, run:

```bash
python analysis/analyze.py
```

The script reads CSV files in `data/`. It drops practice trials, misses, incorrect responses, and responses under 200 ms. It also removes reaction times more than 3 SD above that participant's mean for the condition. It saves the condition means, SDs, standard errors, and participant counts to `results/tables/stroop_summary.csv`. It saves two PNGs in `results/figures/`:

- `reaction_time_by_condition.png` shows condition means, standard error bars, and each participant's mean.
- `reaction_time_distribution.png` shows correct-trial reaction times for each condition.

## Results

Three participants completed the 10-trial task. After cleaning, mean reaction time was 0.564 seconds for congruent trials and 0.695 seconds for incongruent trials, a difference of about 132 ms in the predicted direction. With only three participants, treat this as a pilot result; more participants are needed to judge the effect reliably. The summary table is saved in `results/tables/stroop_summary.csv`.

The first figure shows the condition means, standard errors, and individual participant means. In this sample, responses were slower on incongruent trials, though the participants varied considerably.

![Mean reaction time by condition](results/figures/reaction_time_by_condition.png)

The second figure shows the spread of correct-trial reaction times. Incongruent trials include several slower responses, which contribute to the larger variability in that condition.

![Correct-trial reaction time distribution](results/figures/reaction_time_distribution.png)

## References

MacLeod, C. M. (1991). Half a century of research on the Stroop effect: An integrative review. *Psychological Bulletin, 109*(2), 163–203. https://doi.org/10.1037/0033-2909.109.2.163

Stroop, J. R. (1935). Studies of interference in serial verbal reactions. *Journal of Experimental Psychology, 18*(6), 643–662. https://doi.org/10.1037/h0054651
