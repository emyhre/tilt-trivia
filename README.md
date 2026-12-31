# Tilt Trivia

A party game for one phone. Play it at https://emyhre.github.io/tilt-trivia/

The files at the top level are the finished game, exactly as the site serves them. Don't edit those by hand: they are built from `workshop/`.

## The workshop

- `workshop/references/starter-packs.js`: every pack and its answers
- `workshop/references/quiz/`: bonus questions, one file per pack
- `workshop/assets/template.html`: the game itself
- `workshop/SKILL.md`: how to write a good pack, for Claude or for people

To rebuild after a change (needs Node):

    node workshop/scripts/build.mjs . --offline workshop/references/starter-packs.js

To check it (needs Python with Playwright):

    python3 workshop/scripts/test_offline.py .

Commit and push, and phones pick up the change the next time they open the game with a signal.
