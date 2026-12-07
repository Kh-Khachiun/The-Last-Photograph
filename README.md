# The-Last-Photograph
Final Project
The Last Photograph is a Python detective game built on one question: is a witness lying, or just remembering wrong? The player investigates a murder in a country house. They search rooms for 12 clues and interview 4 witnesses, whose answers come from attributes. Memory accuracy produces honest time errors, concealed topics produce lies, and sensitive topics make a witness defensive. The player catches lies by matching statements against evidence. A caught witness admits the truth and becomes more careful. To accuse, the player has to prove opportunity, motive and concealment. Their reconstruction of the case is scored out of 100, with partial credit for the timeline, and a final twist recasts the whole story. The game has a text version and a Pygame version with art and sound generated in code.

b. Usage

py gui.py 7 runs the graphical version with seed 7, so it plays the same every time.
py game.py runs the text version with menus 1–7.
py -m pytest runs the 28 tests.
Input: clicking clues or choosing menu options, picking questions, flagging a contradiction (statement plus evidence), and a final accusation (murderer, motive, history, timeline order).
Output: evidence cards, witness answers (possibly distorted or concealed), contradiction results, and a score report such as "Murderer 30/30, Timeline 21/25… Total 86/100" with supported and unproven conclusions, followed by the epilogue.
