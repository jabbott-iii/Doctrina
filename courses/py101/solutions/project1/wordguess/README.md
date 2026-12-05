# Word Guess

A terminal game: find a hidden word one letter at a time, before you run out of wrong guesses.

## How to play

The game picks a word and shows a `_` for each of its letters. Guess one letter at a time. A right
guess shows the letter everywhere it appears in the word; a wrong guess uses up one of your wrong
guesses. Find every letter to win the round. After each round, the game asks whether you want to
play again, and when you stop, it says how many words you found.

## How to run

You need Python 3.12 or later. The game uses only Python's standard library, so there is nothing
to install. In a terminal, in this folder:

```bash
python wordguess.py
```

Options:

- `--category NAME`: where the words come from: `animals`, `fruit`, `space`, or `any`
  (default `any`)
- `--max-wrong N`: the wrong guesses allowed in each round, 1 to 10 (default 6)
- `--seed N`: a seed, so that the same words come up again

`python wordguess.py --help` lists them too.

## Example session

```bash
python wordguess.py --seed 2 --category animals --max-wrong 3
```

```text
Word Guess: find the hidden word, one letter at a time.
Category: animals. Wrong guesses allowed: 3.

Word: _ _ _ _ _ _
Wrong guesses left: 3
Guess a letter: e
Yes, e is in the word.

Word: _ _ _ _ e _
Wrong guesses left: 3
Guess a letter: ab
Type one letter.
Guess a letter: a
Yes, a is in the word.

Word: _ a _ _ e _
Wrong guesses left: 3
Guess a letter: 7
Type a letter from a to z.
Guess a letter: r
Yes, r is in the word.

Word: _ a _ _ e r
Wrong guesses left: 3
Guess a letter: a
You already guessed a.
Guess a letter: s
No s.

Word: _ a _ _ e r
Not in the word: s
Wrong guesses left: 2
Guess a letter: b
Yes, b is in the word.

Word: b a _ _ e r
Not in the word: s
Wrong guesses left: 2
Guess a letter: d
Yes, d is in the word.

Word: b a d _ e r
Not in the word: s
Wrong guesses left: 2
Guess a letter: g
Yes, g is in the word.
You found it: badger!
Play again? (y/n) maybe
Type y or n.
Play again? (y/n) y

Word: _ _ _ _ _ _
Wrong guesses left: 3
Guess a letter: z
No z.

Word: _ _ _ _ _ _
Not in the word: z
Wrong guesses left: 2
Guess a letter: q
No q.

Word: _ _ _ _ _ _
Not in the word: q z
Wrong guesses left: 1
Guess a letter: x
No x.
Out of guesses. The word was beaver.
Play again? (y/n) n
You found 1 of 2 words. Thanks for playing.
```

## Checks

`check_game.py` tests the game's rules with `assert`. Run it after every change:

```bash
python check_game.py
```

```text
All checks passed.
```

## How the code is organized

- `game.py`: the rules, as functions that neither ask for input nor print, so they can be tested.
- `wordguess.py`: the command-line options, the questions to the player, and the messages.
- `words.py`: the word list, by category.
- `check_game.py`: the checks.

## License

The MIT License; see `LICENSE`.

## Tools used

(A learner's README says here which generative AI tools they used and how, or "none", as the
course's policy asks, and names anyone they discussed the project with. This model was written as
the course's reference for reviewers, so it has no such note.)
