---
name: tilt-game
description: Use when the user wants a new pack for Tilt Trivia, their heads-up style phone guessing game (tilt down for right, up to pass), on a theme they give, one picked from suggestions, or "surprise me".
---

# Tilt Trivia packs

Tilt Trivia is one web page with a menu of word packs. A player holds the phone facing friends, on the forehead or out in front. The friends give clues without saying the word. The player tips the phone down for a right answer and up to pass, against a countdown with sounds.

The game is built and tested. Your job is usually to add one pack to the user's existing game, not to make a new page.

Files here:
- `references/starter-packs.js`: the finished packs. Read one or two for the format, word style and art style. Don't reuse its words.
- `references/quiz/`: bonus questions, one file per pack, named by the pack's id. Not every pack has them.
- `scripts/build.mjs`: checks packs and builds the page.
- `scripts/test_tilt.py`: plays rounds with simulated tilting (needs Playwright).
- `scripts/test_bonus.py`: plays the bonus round.
- `scripts/test_offline.py` and `assets/offline/`: the version that plays with no internet.
- `assets/drama.mp3` and `assets/trombone.mp3`: the orchestra cue before a bonus question and the sad trombone after a wrong answer, made by the scripts in `scripts/sound/` from public domain (CC0) samples. The build puts it in `sounds.js`.
- `assets/template.html`: the game page. Leave it alone unless the user asks for a change to the game itself; then run the test again.

The page also has a "Make a new pack" button that writes simple packs itself. Packs made here are better researched and have their own picture.

"Heads Up!" is another company's game, so don't use that name.

## 1. Get the theme

If the request already names a theme, start. Otherwise ask once, with a question card if there is one:

1. **What's the theme?** Offer "Surprise me" and "Suggest some themes", and let them type their own.
2. **Who's playing?** Offer: family with teens, adults only, mixed ages with younger kids.

If they skip the second question, assume adults and teens together.

- **Surprise me:** choose it yourself and don't ask for approval. Go topical (search for what's big this week or season) or specific and a little odd, such as things in a junk drawer or bad jobs. Say what you picked in one line.
- **Suggest some themes:** ask one more question with four themes to tap. Make them different: one topical, one nostalgic, one physical and easy to act out, one odd. Then build the one they pick.

## 2. Find the game

List the user's artifacts and look for "Tilt Trivia". Read its live `packs.js` and save it as `current.js`, exactly as it is, without any tag the reading tool puts around it. That file is the truth: it may hold packs that aren't in this skill. If its last line names question files that aren't in `references/quiz`, save those `quiz-<pack id>.js` files beside it too. Don't repeat a theme it already has.

If there is no such artifact, you'll create it in step 6, with `references/starter-packs.js` as `current.js`.

## 3. Research

Good words come from research, not only from the first things that come to mind.
- Run several searches at the same time, usually 5 to 12: the theme's famous people and things, this year's news, hits and memes, slang, old favorites, funny moments and local references.
- Open the best one or two lists or year-end pages for more.
- If you can start subagents, the user is happy for you to run them in parallel. They suit wide themes: give each one or two topics and the word rules below, and ask for 40 candidates. You choose the final words.
- Check that recent names and titles are real, spelled right and widely known. Before using a real person or animal in the news, check for a recent death or bad news.

## 4. Choose the words

Aim for 120 to 220 words in 5 to 7 topics, with 22 to 40 in each. A fast player gets through 15 to 20 a round. Each topic is a filter, so give it a short, plain name. Make one topic called "Act it out" for people who like to act: the theme's most actable characters, places, dances and moves.

**The answer test comes first: the second someone says it, does everyone agree it's right?** Usually that means a proper noun: a person, title, brand, place, team, character or catchphrase. Otherwise it's the plain, usual name of one thing, such as "Skunk" or "Flat tire". Never use a description or a scene that could be worded five ways, such as "Fitting falling blocks" (use "Tetris"), "Raccoon in the cooler" ("Raccoon") or "Moss on the roof" ("Moss"). Before building, read every entry again and fix or drop any that fails.

**The theme test comes next: seen on its own, would the word still remind you of this pack?** Pick the specific thing over the general one: in a Northwest pack, "Ballard", "J.P. Patches" and "Aroma of Tacoma", not "Tent" or "Umbrella". This goes for "Act it out" too: use the theme's own characters, places and moves ("Donkey Kong", "Fremont Troll"), not "Barrel" or "Binoculars".

A good word:
- is known by nearly everyone playing. If the clue-givers don't know it, the round stops. When in doubt, leave it out.
- can be described, acted or sung at. Abstract ideas mostly don't work.
- is one to four words, and never over 34 characters. It has to be read across a room.
- has no extra words the guesser must also say: "Tickle Me Elmo", not "Tickle Me Elmo riots".

Mix about half easy, a third medium and the rest hard but gettable. Avoid near duplicates, and sets where one answer gives away the next. Keep it kind: no digs at anyone's looks, no party politics, sex or cruelty. With anyone under 21 playing, leave out drinking. Never use the players' private details.

## 5. Write the pack

Write `new.js` with one `PACK({...})` in the format of the starter packs:
- `id`: unique, such as `junk-drawer`. Never change an existing pack's id: it holds players' used words.
- `added`: the date and time now, such as `2026-12-30T20:00-08:00`. The Newest view goes by it.
- `groups`: the menu filters it belongs under, one or more of `sports`, `screen` (music, movies, TV), `places`, `throwback`, `games`, `food`, `now` (shown as Trending: this year and seasonal).
- `long`: set to true only for a pack of quotes or song titles. It allows entries of up to 48 characters. For songs, use titles, never lines of lyrics.
- `title`: one to three words, up to about 16 characters, for the menu.
- `bg`: a deep color, different from its neighbors in the menu. `btn`: a lighter shade of it. `pop`: one bright color, with `popink` as the dark text on it.
- `hero`: SVG shapes for a 300 by 180 viewBox, without the `<svg>` tag: one lively picture of the theme in large flat shapes. It shows small in the menu, so keep it simple. Draw your own things, never known characters or logos.
- `topics`: `bg` and `fg` for each. The whole screen turns this color, so go bold. Avoid plain green, orange and dark red where you can: they mean right, pass and time up.

### Bonus questions (optional)

After a round, a player can pick one of up to three answers they got right, spin an easy or hard wheel, and answer one question for extra points. A pack has this only if it has a question file. Add one when the user asks for it.

Write `quiz/<pack id>.json` beside `new.js`: `{"Game Boy":[[1,"Which puzzle game came with the original?","Tetris","Pac-Man","Asteroids"],[2,...]]}`. Each question is 1 for easy or 2 for hard, the question, the right answer, then two wrong ones.
- Cover about 50 of the pack's words, exactly as spelled there, with two easy and two hard questions each.
- The player already knows the word, so ask about it. The word itself is never the answer, and the question never hints at the answer.
- Easy: most people who know the word would get it. Hard: a real fan would get it, or enjoy guessing.
- Wrong answers are the same kind of thing as the right one, and believable. Never invent song or album titles.
- Questions stay under 125 characters and answers under 36. No lyrics.
- Look the facts up, and have the finished file checked by a second reader or subagent that searches anything doubtful. Leave out facts that change.

## 6. Build, test, publish

1. Run `node <this skill's folder>/scripts/build.mjs out --link <artifact link> new.js current.js`. New packs go first in the menu. Fix every error.
2. If Playwright is available, run `python3 <this skill's folder>/scripts/test_tilt.py out shots` and look at the menu and the new pack.
3. **Adding a pack:** publish only `out/packs.js` to the existing artifact, with `out/quiz-<pack id>.js` for each question file that is new or changed. Leave its `index.html` alone; it may be newer than the template here.
4. **No game yet:** publish `out/index.html`, `out/packs.js`, `out/sounds.js` and every `out/quiz-*.js` as a new private artifact titled "Tilt Trivia". Then build again with its link and publish `index.html` once more. Then declare these capabilities, all of them:
   `{"motion": {}, "ui": {"claims": "all"}, "sample": {"webSearch": true}, "db": {"rules": [{"path": "", "read": "view", "write": "admin"}]}}`

Packs made with the button live in the page's database, not in `packs.js`. Don't touch them unless asked.

## 7. The offline version

A page on claude.ai needs internet to open. The offline version is the same game on an ordinary web host, where it saves itself on the phone. It has no pack maker; packs made in the Claude version are carried over with "Copy pack" and "Add a copied pack".

If the user has one, update it when you add a pack:
1. Build it with `--offline`: `node <this skill's folder>/scripts/build.mjs site/tilt-trivia --offline new.js current.js`, and run `python3 <this skill's folder>/scripts/test_offline.py site/tilt-trivia`.
2. Put every file from that folder where the user hosts it, replacing the old ones. It is a public website, so ask before the first time you put it anywhere, and change nothing else on that site.
3. Phones that have the game download new packs when it's opened with a signal and show them on the menu. "Check for new packs" there says how it's going.

## 8. Hand over

Be short: the pack's name, word count and topics, and that it's at the top of the menu after a reload.

If this is their first time with the game, also say:
- Open it in Safari or Chrome, or from a Home Screen icon, not in the Claude app, which doesn't pass on the phone's motion. Give the link as text to paste into the address bar, since tapping it may open the app.
- Allow motion when asked. The page may reload once; then tap Start again.
- On iPhone, Share, then Add to Home Screen with "Open as Web App" on, hides Safari's bars.
