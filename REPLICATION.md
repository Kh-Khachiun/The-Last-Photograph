# Replication Instructions: The Last Photograph

INFO SCI 102 final project, Khachiun Khuderchuluun.
A detective game written in Python with a Pygame picture interface and a text version.

## 1. Tested environment

| Item | Value |
|---|---|
| Operating system | Windows 11 Pro (build 10.0.26300), 64-bit |
| Python | 3.14.0 (64-bit, from python.org, run with the `py` launcher) |
| CPU | Intel Core Ultra 7 165U |
| RAM | 32 GB |
| Graphics | Intel Graphics (integrated); no dedicated GPU needed |
| Display | Any; the window scales and can be resized or made full screen (F11) |

The game is light. Any computer that runs Python 3.10 or newer with a screen and speakers should work. It should also run on macOS and Linux (use `python3` instead of `py`), but it was only tested on Windows.

## 2. Required software (exact versions tested)

| Package | Version tested | Required? | Purpose |
|---|---|---|---|
| Python | 3.14.0 | Yes | Language runtime |
| pygame-ce | 2.5.8 | Yes | Window, drawing, sound (picture version) |
| rich | 15.0.0 | Yes | Styled terminal output (text version) |
| pytest | 9.0.3 | Only for tests | Runs the unit tests |
| pyttsx3 | not installed during testing (any recent version) | No | Optional spoken dialogue |

`requirements.txt` lists the minimums: `pygame-ce>=2.4`, `rich>=13`, `pytest`.

To check your own versions:

    py --version
    py -m pip show pygame-ce rich pytest pyttsx3

## 3. Installation

1. Install Python 3.10 or newer from https://www.python.org/downloads/ (tick "Add python.exe to PATH").
2. Open a terminal in the `code` folder. In File Explorer, click the address bar, type `cmd`, press Enter.
3. Install the libraries:

       py -m pip install -r requirements.txt

4. Optional, for spoken dialogue:

       py -m pip install pyttsx3

To pin the exact tested versions instead:

    py -m pip install pygame-ce==2.5.8 rich==15.0.0 pytest==9.0.3

## 4. Data and models

None to download.

- No dataset, no trained model, no API key and no internet connection are needed.
- The whole case (story, evidence, witnesses, dialogue, solution) is stored as Python data in `case_data.py`.
- All pictures are drawn in code (`art.py`) and all sounds and music are synthesized in code (`audio.py`). There are no image or audio files.
- Spoken dialogue (`voice.py`) uses pyttsx3 with the voices built into Windows. If pyttsx3 or a voice is missing, the game runs silently without voices.

## 5. Launching and playing

Run every command from the `code` folder.

| Command | What it does |
|---|---|
| `py gui.py` | Starts the picture version (main game) |
| `py gui.py 42` | Same, with a fixed random seed, so witness answers come out the same every run (any whole number works) |
| `py game.py` | Starts the original text version in the terminal (type the menu number and press Enter) |
| `py -m pytest` | Runs the unit tests |

How to play the picture version:

- **Search a room**: click a room in the hall, then click objects that look out of place. Each clue opens a card saying what it proves and what it does not. Some objects stay locked until you find the clue or hear the statement that points to them; clicking a locked object gives a hint.
- **Interview a guest**: click a portrait. Questions marked EVIDENCE appear once you hold the clue they depend on.
- **Flag a contradiction**: pick a statement, select the evidence that proves it wrong, press Present evidence.
- **Confront a suspect**: needs opportunity, motive and proof they hid something; the screen lists what is still missing.
- **Final accusation**: name the killer, the motive, what happened in 1998, and put four events in order.

Keys:

| Key | Action |
|---|---|
| Mouse | All interaction |
| Esc | Back to the hall |
| M | Sound on/off |
| V | Voices on/off |
| F11 | Full screen on/off |

## 6. Expected outputs

- `py gui.py` opens a window with the title screen "The Last Photograph". Clicking through leads to the hall with the rooms and the four guests' portraits.
- After the final accusation the game shows a score report out of 100, broken down by killer, motive, 1998 backstory, timeline and supporting evidence, followed by the epilogue.
- The game scores with `scoring_mine.py` (my own scoring code), which both test files check.
- `py game.py` prints the same case as a numbered menu in the terminal and ends with the same score report.
- `py -m pytest` ends with:

      29 passed

  (25 tests in `tests/test_game.py` and 4 in `tests/test_my_scoring.py`.)
- With a fixed seed (`py gui.py 42`), the same choices give the same witness answers and the same score on every run.
