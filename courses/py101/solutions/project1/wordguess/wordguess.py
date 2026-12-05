"""Word Guess: find a hidden word one letter at a time, before you run out of wrong guesses.

Run it from a terminal: python wordguess.py --help lists the options.
"""

import argparse
import random
from collections import Counter

from game import choose_word, closing_line, guess_problem, masked, outcome, wrong_guesses
from words import WORDS


def ask_letter(guessed):
    """Ask until the player types one new letter, and return it in lowercase."""
    while True:
        text = input("Guess a letter: ").strip().lower()
        problem = guess_problem(text, guessed)
        if problem == "":
            return text
        print(problem)


def ask_yes_no(question):
    """Ask question until the player answers yes or no, and return True for yes."""
    while True:
        answer = input(question).strip().lower()
        if answer in ["y", "yes"]:
            return True
        if answer in ["n", "no"]:
            return False
        print("Type y or n.")


def play_round(word, max_wrong):
    """Play one round with word, and return "won" or "lost"."""
    guessed = set()
    while outcome(word, guessed, max_wrong) == "playing":
        wrong = wrong_guesses(word, guessed)
        print()
        print("Word:", masked(word, guessed))
        if wrong:
            print("Not in the word:", " ".join(wrong))
        print("Wrong guesses left:", max_wrong - len(wrong))
        letter = ask_letter(guessed)
        guessed.add(letter)
        if letter in word:
            print(f"Yes, {letter} is in the word.")
        else:
            print(f"No {letter}.")
    result = outcome(word, guessed, max_wrong)
    if result == "won":
        print(f"You found it: {word}!")
    else:
        print(f"Out of guesses. The word was {word}.")
    return result


def main():
    categories = sorted(WORDS) + ["any"]
    parser = argparse.ArgumentParser(
        description="Find a hidden word one letter at a time, before you run out of guesses."
    )
    parser.add_argument("--category", default="any",
                        help="where the words come from: " + ", ".join(categories))
    parser.add_argument("--max-wrong", type=int, default=6,
                        help="wrong guesses allowed in each round, 1 to 10 (default 6)")
    parser.add_argument("--seed", type=int, help="a seed, to repeat the same words")
    args = parser.parse_args()
    if args.category not in categories:
        parser.error(f"--category must be one of: {', '.join(categories)}")
    if args.max_wrong < 1 or args.max_wrong > 10:
        parser.error("--max-wrong must be from 1 to 10")
    if args.seed is not None:
        random.seed(args.seed)

    print("Word Guess: find the hidden word, one letter at a time.")
    print(f"Category: {args.category}. Wrong guesses allowed: {args.max_wrong}.")
    results = Counter()
    playing = True
    while playing:
        word = choose_word(WORDS, args.category)
        results[play_round(word, args.max_wrong)] += 1
        playing = ask_yes_no("Play again? (y/n) ")
    print(closing_line(results["won"], results["won"] + results["lost"]))


if __name__ == "__main__":
    main()
