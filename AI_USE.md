# AI Use and External Resources Disclosure

## AI tools used
- **Claude (Anthropic)**, Claude Opus models, used through the Claude app with access to my project folder.

## What Claude contributed

- **Brainstorming:** feedback on my plot-twist idea (the detective is the real killer), including motive and foreshadowing. I chose the final design (an epilogue twist with planted clues, scoring unchanged). Claude drafted the twist sections in my design docs and in `case_data.py` (E12, ELE_Q11, the opening notebook and the epilogue).
- **Initial code generation:** 
  - `case_data.py`: my three design docs transcribed into Python data, plus some added lines (admission and confrontation lines, THO_Q10).
  - `models.py`: the Evidence, Witness and Case classes, including `Case.check_contradiction` and `Case.can_confront`.
  - `testimony.py`: the initial testimony engine for memory, concealment and time distortion, before I added my caught-witness rule.
  - `game.py` and `ui.py`: the initial text version of the game and its styled terminal interface.
  - `gui.py`: the initial Pygame graphical version.
  - `art.py`: all images, drawn in code from basic shapes.
  - `audio.py`: all sound effects and music, generated in code.
  - `tests/test_game.py`: initial tests for the game, alongside the test I wrote for my caught-witness rule.
- **Debugging and review:** found and fixed two bugs in my `evaluate` function in `scoring_mine.py` (the timeline was compared to `solution["timeline"]`, which does not exist, instead of `case.data.RECONSTRUCTION_EVENTS`, and the evidence category was never scored). Reviewed my testimony rule: made my test's assert strict (`<` instead of `<=`) and added a check that raises ValueError unless `error_scale` is between 0 and 1.

## My own work
- **The full design:** story, characters, dialogue, evidence, witness rules (what memory, concealment and sensitivity should do, so witnesses make mistakes as well as lie), the contradiction table, the confrontation requirements and the scoring design (categories, weights, multiple-choice options). These are in `Story_Bible.md`, `Evidence_Matrix.md` and `Interview_Script.md`.
- **My own code:**
  - `scoring_mine.py`: I wrote all the function bodies. The game (`game.py`, `gui.py`) and all tests use it as the scoring module.
  - `tests/test_my_scoring.py`: tests for my scoring code.
  - The caught-witness rule in `testimony.py`: a new `error_scale` in `distort_time` that shrinks the maximum time error, and in `build_response` a witness who has been caught lying (`witness.caught > 0`) gets `error_scale = 0.5`, so they become more careful. Its test is `test_caught_witness_has_smaller_time_errors` in `tests/test_game.py`.
  - Finishing the groundwork: I completed, refined and adapted the initial code Claude provided, making the components work with my design and bringing the game to its final form.

## External resources
Libraries only. No code was copied from them or from anywhere else.
- **pygame-ce** (window, graphics and sound for the graphical version): https://pyga.me
- **rich** (coloured text interface): https://github.com/Textualize/rich
- **pytest** (running the tests): https://pytest.org
- No datasets, APIs, tutorials or other repositories were used.
