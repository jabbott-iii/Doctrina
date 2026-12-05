"""Check Word Guess's rules and word list with assert. Run: python check_game.py"""

import random

from game import (LETTERS, choose_word, closing_line, guess_problem, masked, outcome,
                  wrong_guesses)
from words import WORDS

# masked: hidden letters, shown letters, repeated letters, and letters not in the word
assert masked("otter", set()) == "_ _ _ _ _"
assert masked("otter", {"t"}) == "_ t t _ _"
assert masked("otter", {"o", "t", "e", "r"}) == "o t t e r"
assert masked("otter", {"z"}) == "_ _ _ _ _"

# guess_problem: one problem for each kind of bad guess, and "" for a good one
assert guess_problem("", set()) == "Type one letter."
assert guess_problem("ab", set()) == "Type one letter."
assert guess_problem("7", set()) == "Type a letter from a to z."
assert guess_problem("é", set()) == "Type a letter from a to z."
assert guess_problem("a", {"a"}) == "You already guessed a."
assert guess_problem("a", {"b"}) == ""

# wrong_guesses: only letters not in the word, sorted
assert wrong_guesses("otter", set()) == []
assert wrong_guesses("otter", {"z", "o", "a"}) == ["a", "z"]

# outcome: playing, won, and lost, including the boundary at max_wrong
assert outcome("otter", set(), 6) == "playing"
assert outcome("otter", {"o", "t", "e", "r"}, 6) == "won"
assert outcome("otter", {"o", "t", "e", "r", "a", "b"}, 2) == "won"
assert outcome("otter", {"a", "b", "c", "d", "f"}, 6) == "playing"
assert outcome("otter", {"a", "b", "c", "d", "f", "g"}, 6) == "lost"
assert outcome("ab", {"a", "c"}, 1) == "lost"

# choose_word: a word from the right category, and the same word for the same seed
for category in WORDS:
    assert choose_word(WORDS, category) in WORDS[category]
random.seed(5)
first = choose_word(WORDS, "any")
random.seed(5)
assert choose_word(WORDS, "any") == first
everything = []
for words in WORDS.values():
    everything = everything + words
random.seed(1)
chosen = set()
for _ in range(500):
    chosen.add(choose_word(WORDS, "any"))
assert chosen == set(everything), "'any' should be able to choose every word"

# closing_line: one word, and more than one
assert closing_line(1, 1) == "You found 1 of 1 word. Thanks for playing."
assert closing_line(0, 3) == "You found 0 of 3 words. Thanks for playing."

# the word list: every word is lowercase a to z, with no word listed twice
for words in WORDS.values():
    for word in words:
        assert word != "", "an empty word"
        for letter in word:
            assert letter in LETTERS, word
assert len(everything) == len(set(everything)), "a word is listed twice"

print("All checks passed.")
