"""Planted bugs for grading a learner's own tests in PY101's Project 2.

Each entry plants one bug in a copy of the model solution in weathersum/: in the named file, the
old text becomes the new text. tools/grade_project.py runs the learner's tests on each broken
copy; a good set of tests fails on most of them. Every bug breaks only behavior the brief's
specification states, so tests that follow the specification can catch it.
"""

BROKEN = {
    "leaves out readings dated on the --to date": (
        "readings.py",
        'if end is not None and reading["date"] > end:',
        'if end is not None and reading["date"] >= end:',
    ),
    "numbers problems from 1 at the first row after the header": (
        "readings.py",
        "enumerate(rows[1:], start=2)",
        "enumerate(rows[1:], start=1)",
    ),
    "reports an empty line as a problem": (
        "readings.py",
        "        if not fields:\n            continue\n",
        "",
    ),
    "accepts negative rain": (
        "readings.py",
        'parse_number(rain, "rain_mm", 0.0, MOST_RAIN)',
        'parse_number(rain, "rain_mm", -MOST_RAIN, MOST_RAIN)',
    ),
    "accepts nan, because it checks the range with < and >": (
        "readings.py",
        "    if not low <= value <= high:\n",
        "    if value < low or value > high:\n",
    ),
    "starts each station's lowest temperature at 0": (
        "readings.py",
        '"min_temp_c": min(temps),',
        '"min_temp_c": min(temps + [0.0]),',
    ),
    "lists the table's stations in the order they first appear": (
        "readings.py",
        "    for station in sorted(summary):\n        values = summary[station]\n        lines",
        "    for station in summary:\n        values = summary[station]\n        lines",
    ),
    "prints problems on standard output": (
        "weathersum.py",
        "print(problem, file=sys.stderr)",
        "print(problem)",
    ),
    "exits with status 0 when rows had problems": (
        "weathersum.py",
        "    if problems:\n        sys.exit(1)\n",
        "",
    ),
}
