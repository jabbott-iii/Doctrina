# %% [markdown]
# # Lab 11: answer key
#
# Each tagged cell replaces the lab cell with the same tag. `tools/check_lab.py` runs the lab with
# these answers and fails if any check fails. The untagged Markdown cells explain each answer and
# the mistakes learners commonly make; the checker ignores them.

# %% [markdown]
# ## Exercise L11.1
#
# A path's `.name` is its last part, `.stem` drops the suffix, `.suffix` keeps the dot, and
# `.parent` is a `Path` itself, so `.parent.name` is the folder's own name. The common mistakes
# are `n3 = "csv"` (without the dot) and `n4 = "stations/harbor"`, which is the parent's whole
# path, not its name. For `q`, `p.parent / "summary.json"` is the answer; `p / "summary.json"`
# puts the file inside a "folder" named `2026-11.csv`, and `Path("summary.json")` loses the
# folders.

# %% tags=["answer-L11.1"]
n1 = "2026-11.csv"
n2 = "2026-11"
n3 = ".csv"
n4 = "harbor"
q = p.parent / "summary.json"

# %% [markdown]
# ## Exercise L11.2
#
# The difference is the mode: `"w"` empties the file first and `"a"` keeps it. Learners who open
# with `"w"` in `add_entry` lose the old lines, which the check catches. Those who write the
# entries without `"\n"` get one long line, and those who read with `file.readlines()` keep the
# newlines; the checks catch both. `.splitlines()` on `file.read()` is as good as the loop.

# %% tags=["answer-L11.2"]
def write_log(path, entries):
    """Write each entry on a line of its own, replacing the file's contents."""
    with open(path, "w", encoding="utf-8") as file:
        for entry in entries:
            file.write(entry + "\n")


def add_entry(path, entry):
    """Add entry as a new line at the end of the file."""
    with open(path, "a", encoding="utf-8") as file:
        file.write(entry + "\n")


def read_log(path):
    """Return the file's lines, without their newlines."""
    lines = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            lines.append(line.rstrip("\n"))
    return lines


# %% [markdown]
# ## Exercise L11.3
#
# `Zürich` is six characters and seven bytes: `ü` is `C3 BC` in UTF-8. Read as cp1252, each of
# those bytes becomes a character of its own, `Ã` and `¼`, so the string has seven characters.
# Learners who answer `b1 = 6` count characters, not bytes; the point of the exercise is that the
# two differ once a text leaves ASCII.

# %% tags=["answer-L11.3"]
b1 = 7
b2 = "ZÃ¼rich"

# %% [markdown]
# ## Exercise L11.4
#
# `DictReader` uses the header row as the keys and gives every value as a string, so the
# conversion is the exercise. The common mistakes are forgetting it (the check reports the first
# row with `'8.5'` in quotes), converting `date` with `float` (a `ValueError`), and splitting
# lines on `,` by hand, which cuts the first station's name in two. Updating `row` in place and
# appending it is as good as building a new dictionary.

# %% tags=["answer-L11.4"]
def read_readings(path):
    """Return the rows of a readings CSV file as dictionaries, with the numbers as floats."""
    readings = []
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            readings.append({
                "station": row["station"],
                "date": row["date"],
                "temp_c": float(row["temp_c"]),
                "rain_mm": float(row["rain_mm"]),
            })
    return readings


# %% [markdown]
# ## Exercise L11.5
#
# The dictionary pattern from Module 8 builds the totals; `sorted(totals)` gives the stations in
# alphabetical order. The sums here print as `14.4` and `6.1` even without rounding, but other
# data wouldn't: `0.1 + 0.2` is `0.30000000000000004`, which is why the exercise asks for it.
# Writing `f"{total:.1f}"` instead of `round(total, 1)` also passes. Learners who join the values
# with `","` by hand lose the quotes around `Harbor, north pier`, so the check reads three
# columns.

# %% tags=["answer-L11.5"]
def write_rain_totals(path, readings):
    """Write each station's total rain, alphabetically, to a CSV file at path."""
    totals = {}
    for reading in readings:
        station = reading["station"]
        totals[station] = totals.get(station, 0) + reading["rain_mm"]
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["station", "total_rain_mm"])
        for station in sorted(totals):
            writer.writerow([station, round(totals[station], 1)])


# %% [markdown]
# ## Exercise L11.6
#
# `json.dump` raises `TypeError: Object of type set is not JSON serializable` on the set, which is
# why the exercise asks for a list. Building a new dictionary leaves `details` alone; learners who
# write `details["sensors"] = sorted(...)` change the original, and the check says so. The tuple
# needs no help: `json` writes it as an array, and an array always loads as a list, so `j1` is
# `[54.5, -3.2]`. Learners who answer `(54.5, -3.2)` expect the type to survive the trip.

# %% tags=["answer-L11.6"]
def save_details(path, details):
    """Save details as JSON, with its set of sensors as a sorted list."""
    data = {
        "name": details["name"],
        "location": details["location"],
        "sensors": sorted(details["sensors"]),
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_details(path):
    """Return the dictionary saved as JSON at path."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


j1 = [54.5, -3.2]

# %% [markdown]
# ## Exercise L11.7
#
# Each call handles one level: a dictionary adds its own `rain_mm` and then whatever each of its
# values holds, a list adds whatever each item holds, and anything else, the base case, adds 0.
# The float under `"rain_mm"` is counted once, by the dictionary that holds it; its own call
# returns 0, since a float is in the base case. Common mistakes:
#
# - Returning from inside the loop, after the first value only: `total_rain(NETWORK)` then
#   returns 0, because the first value is the string `"Coast"`.
# - Adding `data["rain_mm"]` without the `None` test, which raises `TypeError` on the contact.
# - Testing `type(data) == dict` works too, but `isinstance` is the usual test, and it accepts
#   subclasses of `dict`.

# %% tags=["answer-L11.7"]
def total_rain(data):
    """Return the total of the values under "rain_mm" anywhere in data, skipping None."""
    total = 0
    if isinstance(data, dict):
        if data.get("rain_mm") is not None:
            total = total + data["rain_mm"]
        for value in data.values():
            total = total + total_rain(value)
    elif isinstance(data, list):
        for item in data:
            total = total + total_rain(item)
    return total


base = "other"

# %% [markdown]
# ## Exercise L11.8
#
# The function follows `total_size` in the reading: a file that matches goes into the list, and
# a folder's list is added to it. Common mistakes are calling `find_files` without keeping its
# result, which finds only the top folder's files (none here); comparing `path.name.endswith`
# with a suffix given without its dot; and appending folders, whose `suffix` is `""`. A folder
# named `old.csv` would match `path.suffix == suffix`, which is why the key tests `is_dir` first.

# %% tags=["answer-L11.8"]
def find_files(folder, suffix):
    """Return every file under folder, at any depth, whose suffix is suffix."""
    found = []
    for path in folder.iterdir():
        if path.is_dir():
            found = found + find_files(path, suffix)
        elif path.suffix == suffix:
            found.append(path)
    return found
