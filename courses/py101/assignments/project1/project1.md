---
description: "PY101 Project 1: build a terminal game in Python with options, checks, and input that
  can't crash it, and publish it on GitHub with a README and a license."
---

# Project 1: A terminal game

**Objectives:** LO-5.4, LO-7.1, LO-8.1, LO-8.2, LO-9.2, LO-9.3, LO-9.4, LO-10.1, LO-10.2, and
LO-10.3, and again LO-3.2 and LO-4.3\
**Prerequisites:** Modules 1–10, and the Git and GitHub setup from
[Module 10](../../modules/10-version-control-with-git-and-github/index.md)\
**Time:** about 8 hours

In this project you build a game that runs in a terminal, and publish it on GitHub, where anyone
can read its code, play it, and see how you built it. It is the first piece of your portfolio.
You choose the game, from the ideas below or one of your own; every game must meet the same
requirements, which put Modules 3–10 to work together. When you finish, you check your project
against the checklist and score it with the rubric at the end of this page.

## Choose a game

Pick one of these, or a game of your own of about the same size. Each idea lists what the game
must do at least; add more if you like, after the requirements are met.

- **Word guessing.** The game picks a hidden word and shows a `_` for each letter. The player
  guesses one letter at a time, and loses after a set number of wrong guesses. Words come in
  categories, the player can choose one, and the game says which letters were wrong.
- **Text adventure.** The player moves between at least six rooms by typing commands such as
  `go north`, `take lamp`, `look`, and `inventory`. Every room is an entry in a dictionary, with
  its description, its exits, and its items. The player wins by reaching a goal, such as opening
  a locked door with a key found elsewhere. Something is random: where an item starts, or a
  wandering character.
- **A dice game against the computer.** For example, a race to 50 points in which each turn the
  player rolls a die as often as they dare and banks the total, but a roll of 1 loses the turn's
  points. The computer plays by a simple rule, such as banking at 20 or more. The game shows the
  score after every turn.
- **A quiz.** Questions come from a question bank: a list of dictionaries, each with a question,
  its choices, the right answer, and a topic. The game asks a set number of questions in random
  order, accepts an answer by its letter, keeps the score, and ends with the score for each topic.

Your own idea is fine if it needs input from the player, randomness, a dictionary, and a list or
set, and if its rules can be written as at least five functions. Check it against the
requirements before you start.

## Requirements

### The game

- It runs from a terminal, with `python <game>.py`, and plays a complete game to a win, a loss,
  or the player's choice to stop.
- It handles every line the player can type without crashing: an empty line, spaces, a word where
  a number goes, a number out of range, an unknown command, and an answer given twice. Each time,
  it says what was wrong and asks again.

You don't need to handle the player pressing Ctrl+C, or Ctrl+D (Ctrl+Z then Enter on Windows),
which stop a program on purpose. Module 12 shows how.

### The code

- The game's rules are in functions that take values and return values, and never call `input`
  or `print`. They live in a module of their own, such as `game.py`, apart from the script that
  talks to the player.
- The script that talks to the player has a main guard, so importing it runs nothing.
- The game keeps its data in lists, dictionaries, or sets, wherever one fits: a dictionary for
  anything the game looks up, and a list or set for a collection.
- It uses `random` for its randomness, and at least one other part of the standard library
  where it helps, such as `collections.Counter` for a tally or `datetime` for a date.

### The command line

- It reads its options with `argparse`, and has `--seed`, which seeds `random` before the first
  random choice, so that the same seed and the same typed input give the same game.
- It has at least one more option that changes the game, such as a difficulty, a category, a
  target score, or a number of questions, with a default.
- `--help` describes every option, and a bad option value stops the game with an error message
  and exit status 2.

### The checks

- A check script, `check_<game>.py`, imports the rule functions and tests each of them with
  `assert`, including at least one edge case each: an empty input, the last guess allowed, a tie.
  It prints `All checks passed.` at the end.

### The repository

- The project is a Git repository with at least 10 commits. Each commit is one change, and its
  message follows Module 10's conventions.
- Its `.gitignore` keeps Python's cache, virtual environments, and anything else generated out of
  the repository, from the first commit on.
- It has a license, in a file named `LICENSE`. The
  [MIT License](https://choosealicense.com/licenses/mit/) is a common choice for small projects:
  it lets anyone reuse your code if they keep your copyright notice and the license with it. Fill
  in the year and your name, or your GitHub username if you would rather not publish your name.
- It is published as a public repository on GitHub.
- Its `README.md` tells a stranger what the game is, how to play it, which Python it needs, the
  exact command to run it, its options, how to run the checks, and its license. It shows an
  **example session**: a real run, with the command (using `--seed`, so a reader can repeat it)
  and everything the game printed, the player's typing included.
- The README ends with a section that says which generative AI tools you used and how, or
  "none", and names anyone you discussed the project with, as the course's
  [policies](../../README.md#policies) ask. For this project, AI tools may explain a concept, an
  error message, or documentation, but not write or fix your code.

## Suggested steps

You can work in any order, but this one commits working code at every step. Run your check script
before every commit.

1. **Plan** (about 30 minutes). Write the rules in plain sentences, and list the functions they
   need, with what each takes and returns. Decide what the game's data looks like.
2. **Set up the repository** (about 15 minutes). Make the project's folder, `git init`, and commit
   a `.gitignore` first, before Python writes anything to ignore.
3. **Write the rules and their checks** (about 2 hours). Write one rule function at a time, with
   its checks, and commit each one when its checks pass.
4. **Write the game loop** (about 1.5 hours). Connect the rules to `input` and `print` in the
   script, and play it.
5. **Handle bad input** (about 1 hour). Type everything you can think of at every question, and fix
   each crash with an input-validation loop (Module 4). To check text before converting it with
   `int`, test each character with `in "0123456789"`, as Module 6 showed: `isdigit()` accepts
   characters, such as `²`, that `int` rejects.
6. **Add the options** (about 1 hour). Add `argparse`, `--seed`, and your other option, and check
   that two runs with the same seed and the same input match.
7. **Publish** (about 1 hour). Write the README, record an example session, add the license, and
   push to GitHub. Then follow your README in a fresh clone, as a stranger would.
8. **Review** (about 30 minutes). Work through the checklist, score your project with the rubric,
   and fix what you can.

## Checklist

Before you call the project done, check that every answer is yes.

- [ ] A complete game runs with `python <game>.py`.
- [ ] Nothing the player types crashes it.
- [ ] The rules are functions in their own module, without `input` or `print`.
- [ ] The script has a main guard.
- [ ] The game uses a dictionary, and a list or a set.
- [ ] It uses `random` and one more part of the standard library.
- [ ] `--seed` makes a run repeatable, and one more option changes the game.
- [ ] `--help` describes every option, and a bad value ends with exit status 2.
- [ ] `python check_<game>.py` prints `All checks passed.`, and every rule function has an edge
      case among its checks.
- [ ] The repository has at least 10 commits, each one change, with clear messages.
- [ ] No generated file was ever committed.
- [ ] `LICENSE` names the year and you.
- [ ] The repository is public on GitHub.
- [ ] The README covers the game, how to run it, its options, the checks, an example session, the
      license, and the AI-tools note.
- [ ] Following the README in a fresh clone works.

## Rubric

Score each criterion 0, 1, or 2 points, for a total out of 16. A project that scores at least 1
on every criterion meets the project's objectives; a 2 is work you could show an employer as it
is.

| Criterion | Not yet (0) | Working (1) | Strong (2) |
| :- | :- | :- | :- |
| 1. The game works (LO-3.2, 4.3) | A complete game can't be played, or it plays by different rules than the README says | A complete game can be played, with a mistake in a rare case | Every rule works as the README says, and the game says clearly what is happening |
| 2. Bad input (LO-3.2, 4.3) | Some typed input crashes the game | Nothing crashes it, but some messages don't say what was wrong | Nothing crashes it, and every message says what was wrong and asks again |
| 3. Functions and modules (LO-5.4, 9.2) | Most of the game is one long function, or importing the script starts the game | Functions with clear names and a main guard, but some rules print or ask for input, or live in the script | Small rule functions in their own module, with no `input` or `print`; the script only talks to the player |
| 4. Data structures (LO-7.1, 8.1, 8.2) | Parallel variables (`room1`, `room2`) or long `if` chains where a collection belongs | Lists and dictionaries, with some lookups done by searching a list | A dictionary for every lookup, a list or set for every collection, and nested data where the game needs it |
| 5. Command line and standard library (LO-9.3, 9.4) | No `argparse`, or `--seed` doesn't make a run repeatable | `--seed` and another option work, but a bad value crashes the game or exits with status 0, or the game uses nothing from the standard library but `random` | Every option has help text and a default, every bad value ends with a clear error and status 2, and the standard library does work the game would otherwise do by hand |
| 6. Checks (LO-5.4) | No check script, or its checks don't compare results | Each rule function has a check, but edge cases are missing | Every rule function has checks with edge cases, and they all pass |
| 7. History (LO-10.1, 10.2) | Fewer than 10 commits, or messages such as "update"; or generated files in the repository | At least 10 commits, but some hold several changes or have vague messages | At least 10 commits, each one change with a clear imperative message, and nothing generated ever committed |
| 8. Publication (LO-10.3) | Not on GitHub, or no README | On GitHub with a README, but a stranger couldn't run the game from it, or the license or AI-tools note is missing | A stranger can run the game from the README alone, its example session matches a real run, and the license and AI-tools note are there |

## When you're done

Share your repository's address with anyone you like: a friend who can try the game, a mentor
who can review it against the rubric, or an employer. Then go on to
[Module 11](../../modules/11-files-and-data-formats/index.md).
