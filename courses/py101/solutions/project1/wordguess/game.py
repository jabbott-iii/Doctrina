"""The rules of Word Guess, as functions that take values and return values.

Nothing here asks for input or prints, so check_game.py can test every rule.
"""

import random

LETTERS = "abcdefghijklmnopqrstuvwxyz"


def choose_word(words, category):
    """Return a random word from words[category], or from every category if category is "any"."""
    if category == "any":
        choices = []
        for name in sorted(words):
            choices = choices + words[name]
    else:
        choices = words[category]
    return random.choice(choices)


def masked(word, guessed):
    """Return word with each letter not in guessed shown as "_", and spaces between letters."""
    shown = []
    for letter in word:
        if letter in guessed:
            shown.append(letter)
        else:
            shown.append("_")
    return " ".join(shown)


def guess_problem(text, guessed):
    """Return what is wrong with text as a guess, or "" if it is one new letter."""
    if len(text) != 1:
        return "Type one letter."
    if text not in LETTERS:
        return "Type a letter from a to z."
    if text in guessed:
        return f"You already guessed {text}."
    return ""


def wrong_guesses(word, guessed):
    """Return the letters in guessed that aren't in word, in alphabetical order."""
    return sorted([letter for letter in guessed if letter not in word])


def outcome(word, guessed, max_wrong):
    """Return "won" if every letter of word is guessed, "lost" if the wrong guesses reached
    max_wrong, or "playing" otherwise."""
    if set(word) <= guessed:
        return "won"
    if len(wrong_guesses(word, guessed)) >= max_wrong:
        return "lost"
    return "playing"


def closing_line(won, rounds):
    """Return the game's last line, for won words found in rounds rounds."""
    if rounds == 1:
        noun = "word"
    else:
        noun = "words"
    return f"You found {won} of {rounds} {noun}. Thanks for playing."
