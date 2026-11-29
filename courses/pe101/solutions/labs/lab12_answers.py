# %% tags=["answer-L12.1"]
def decision_positions(turns):
    return [i for i, row in enumerate(turns)
            if row.get("event") == "model" and row.get("origin") == "tool_result"]

# %% tags=["answer-L12.2"]
def task_prompt(task):
    files = ", ".join(task["files"])
    constraints = " ".join(task["constraints"])
    return (f"{task['goal']} Work in {files}. {constraints} "
            f"Verify with {task['verification']}. Report altered files and the test result.")

# %% tags=["answer-L12.3"]
def check_package(path):
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"],
                          cwd=path, capture_output=True, text=True, check=False)
    return proc.returncode

# %% tags=["answer-L12.4"]
def reviews():
    # A replaces both separators and adds a test for the hyphen case: the whole suite passes and
    # nothing outside the task changes. B replaces underscores with hyphens instead of adding
    # them, so test_label fails on "brake_adjustment". C makes the label change correctly, and
    # every test passes, but it also raises the brakes estimate, which the task said to leave
    # unchanged. Passing tests don't make C acceptable; only reading the diff catches it.
    return {
        "A": ("accept", 'return name.replace("_", " ").replace("-", " ").title()'),
        "B": ("regression", 'return name.replace("-", " ").title()'),
        "C": ("out_of_scope", 'rates = {"flat": 25, "brakes": 45, "inspection": 15}'),
    }
