# %% [markdown]
# # Lab 6: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L6.1
#
# The indices of `"spreadsheet"` run from 0 (`s`) to 10 (`t`). `p5`: -5 is index 6 and -2 is
# index 9, so the slice is indices 6, 7, and 8. `p6`: indices 0, 3, 6, and 9. `p7`: indices 8, 7,
# 6, 5, and 4, backward. The common mistakes are `"reads"` for `p3`, from including the stop, and
# `"ehsdae"` for `p7`, from including index 3. Learners who expect an error for `p8` have mixed up
# slices, which are never an error, with indices.

# %% tags=["answer-L6.1"]
p1 = "p"
p2 = "e"
p3 = "read"
p4 = "sheet"
p5 = "she"
p6 = "sese"
p7 = "ehsda"
p8 = ""
p9 = "IndexError"

# %% [markdown]
# ## Exercise L6.2
#
# `word[:1]` is the first character, or `""` for the empty string, so `capitalize_first` needs no
# `if`. `word[0].upper() + word[1:]` fails only on the empty string, which the check tests.
#
# `text[-n:]` is the common answer for `last_n`, and it is wrong for `n == 0`: `-0` is 0, so
# `text[-0:]` is the whole string. `text[len(text) - n:]` fixes that, but when `n` is more than the
# length the start is negative and counts from the end: `last_n("abc", 5)` would be `"bc"`. The
# `if` handles both.

# %% tags=["answer-L6.2"]
def capitalize_first(word):
    """Return word with its first character in capitals."""
    return word[:1].upper() + word[1:]


def last_n(text, n):
    """Return the last n characters of text, or all of text if it is shorter."""
    if n >= len(text):
        return text
    return text[len(text) - n:]


# %% [markdown]
# ## Exercise L6.3
#
# `m1`: the first `"ss"` starts at index 2. `m2`: `"ss"` appears at 2 and 5. `m5`: `strip("Mi")`
# removes `M` and `i` from the left, then stops at `s`, and removes `i` from the right, then stops
# at `p`; it doesn't remove the word `"Mi"`. `m7`: `"to"`, `"do"`, `""`, and `"list"`. `m8`: a
# string is a sequence of characters, so `join` puts `/` between them. Learners commonly give
# `m3` as `False` or `None`, and `m4` as `"Misissippi"`, replacing only the first match.

# %% tags=["answer-L6.3"]
m1 = 2
m2 = 2
m3 = -1
m4 = "Misisippi"
m5 = "ssissipp"
m6 = 5
m7 = 4
m8 = "a/b/c"
m9 = True

# %% [markdown]
# ## Exercise L6.4
#
# `split()` with no argument drops every extra space, which `split(" ")` wouldn't. The common
# mistake in `email_domain` is `address[address.find("@") + 1:]` with no check: with no `@`, `find`
# gives -1, the slice starts at 0, and the whole address comes back. `is_palindrome` must clean the
# text before reversing it, or `"Never odd or even"` fails on the capital and the spaces.

# %% tags=["answer-L6.4"]
def username(full_name):
    """Return the words of full_name in lowercase, joined by dots."""
    return ".".join(full_name.lower().split())


def email_domain(address):
    """Return the part of address after its first @, or "" if it has none."""
    at = address.find("@")
    if at == -1:
        return ""
    return address[at + 1:]


def is_palindrome(text):
    """Return True if text reads the same backward, ignoring spaces and case."""
    letters = text.replace(" ", "").lower()
    return letters == letters[::-1]


# %% [markdown]
# ## Exercise L6.5
#
# The length check comes first, so a short string never reaches the loop with too few characters,
# and `text[0]` is safe because `or` stops when the length is wrong. Learners who test
# `character.isalnum()` accept `g`, and those who test
# `character.isdigit() or character in "abcdefABCDEF"` accept full-width digits such as `１`; the
# check catches both. Returning `True` inside the loop, after the first good character, is the
# other common mistake.

# %% tags=["answer-L6.5"]
def is_hex_color(text):
    """Return True if text is # followed by six hexadecimal digits."""
    if len(text) != 7 or text[0] != "#":
        return False
    for character in text[1:]:
        if character not in "0123456789abcdefABCDEF":
            return False
    return True


# %% [markdown]
# ## Exercise L6.6
#
# Every function cleans each word with `clean_word`, so they agree on what a word is. The common
# mistakes: counting `split()`'s pieces without dropping `"--"` (77 instead of 76); comparing
# with `target` without lowering it, so `"Garden"` finds nothing; and testing `>=` in
# `longest_word`, which keeps the last of equally long words. `PASSAGE.lower().count("the")` gives
# 11, because it also finds `the` inside `there` and `other`.

# %% tags=["answer-L6.6"]
def clean_word(word):
    """Return word in lowercase, without PUNCTUATION at either end."""
    return word.strip(PUNCTUATION).lower()


def word_count(text):
    """Return the number of words in text."""
    count = 0
    for word in text.split():
        if clean_word(word) != "":
            count = count + 1
    return count


def count_word(text, target):
    """Return how many words of text are target, ignoring case and punctuation."""
    target = target.lower()
    count = 0
    for word in text.split():
        if clean_word(word) == target:
            count = count + 1
    return count


def longest_word(text):
    """Return the first longest word in text, cleaned."""
    longest = ""
    for word in text.split():
        cleaned = clean_word(word)
        if len(cleaned) > len(longest):
            longest = cleaned
    return longest


def average_word_length(text):
    """Return the average length of the cleaned words in text."""
    total = 0
    for word in text.split():
        total = total + len(clean_word(word))
    return total / word_count(text)


# %% [markdown]
# ## Exercise L6.7
#
# Each branch turns a letter into its place in the alphabet, shifts and wraps it with `% 26`, and
# turns it back. Python's `%` gives a result from 0 to 25 for any shift, negative or more than 26,
# so no other case is needed. Learners who test `character.isalpha()` shift `é` (code point 233)
# into some other character; learners who handle only lowercase letters fail on `"Hello, World!"`.

# %% tags=["answer-L6.7"]
def caesar(text, shift):
    """Return text with each letter a-z and A-Z moved shift places along the alphabet."""
    result = ""
    for character in text:
        if "a" <= character <= "z":
            result = result + chr(ord("a") + (ord(character) - ord("a") + shift) % 26)
        elif "A" <= character <= "Z":
            result = result + chr(ord("A") + (ord(character) - ord("A") + shift) % 26)
        else:
            result = result + character
    return result


# %% [markdown]
# ## Exercise L6.8
#
# Undoing the cipher with a shift of -11 gives English, so `SECRET` was made with a shift of 11.
# Only that shift gives a try containing `" the "`. The common mistake is to give 15, the forward
# shift that also undoes it (11 + 15 = 26), which the check's message points out.

# %% tags=["answer-L6.8"]
secret_shift = 0
for shift in range(1, 26):
    attempt = caesar(SECRET, -shift)
    if " the " in attempt:
        secret_shift = shift
        plain = attempt
print(secret_shift, plain)

# %% [markdown]
# ## Exercise L6.9
#
# `q3`: UTF-8 stores `n`, `a`, `v`, and `e` in 1 byte each and `ï` (U+00EF) in 2, so 6 bytes.
# `q4`: each 🐍 (U+1F40D) takes 4 bytes. `q5`: the strings look the same but have different code
# points. `q6`: NFC composes `i` and U+0308 into `ï`. The common mistake is `q1` = 6, from
# assuming the accented letter counts twice.

# %% tags=["answer-L6.9"]
q1 = 5
q2 = 6
q3 = 6
q4 = 8
q5 = False
q6 = True
