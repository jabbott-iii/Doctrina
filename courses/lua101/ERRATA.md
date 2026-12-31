---
description: "Corrections to published LUA101 material, newest first, grouped by edition, with the
  date, the file, and what changed in each one."
---

# Errata

Corrections to published LUA101 material, newest first, grouped by the edition they correct, which
is named by its release date. Each entry gives the date, the file, and what changed, so you can tell
whether the version you used had the error.

## The 2026-11-25 edition

- **December 31, 2026.** On the website, the self-check answers at the end of each reading now stay
  collapsed until you open them; they had shown below an empty box. The answers to Exercises 4.6,
  12.3, and 12.5 and to Question 3 of Self-test 2 show their formulas, not the formulas' LaTeX
  source. The fourth part of Exercise 7.1's answer is numbered 4, not 2.
  [Module 1](modules/01-first-steps/index.md) through
  [Module 14](modules/14-versions-sandboxes-and-hosts/index.md),
  [Exercise 4.6](modules/04-strings-and-patterns/practice.md),
  [Exercise 7.1](modules/07-metatables/practice.md),
  [Exercises 12.3 and 12.5](modules/12-performance-and-memory/practice.md), and
  [Self-test 2](self-tests/self-test-2.md)
- **November 29, 2026.** Module 10's `first_line` example again marks where the file closes
  when the read fails. Lab 13's check now tests the `gcd` range error and the smallest integer,
  and the exercise names the error message, `gcd out of range`. Module 14's summary again lists
  the sandbox's allowlist, hook, error at every instruction, and `pcall` wrapper, which the reading
  still teaches. [Module 10](modules/10-files-os-and-data/index.md),
  [Lab 13](modules/13-lua-and-c/lab13.ipynb), and
  [Module 14](modules/14-versions-sandboxes-and-hosts/index.md)
- **November 27, 2026.** The setup guide now identifies the two notebook cells to run and the
  hererocks installation that supplies Lab 13 with its Lua interpreter, headers, and library.
  [Setup](setup.md)
- **November 27, 2026.** A pending `<close>` local prevents a tail call. A coroutine that ends
  with an error can still have locals waiting to close. The readings now explain when cleanup
  runs and when the caller needs `coroutine.close`.
  [Module 2](modules/02-control-flow-and-functions/index.md),
  [Module 9](modules/09-coroutines/index.md), and [Module 10](modules/10-files-os-and-data/index.md)
- **November 27, 2026.** The table and text readings clarify how Lua finds a length border,
  removes a middle item, and counts UTF-8 code points. The later examples explain why weak
  caches keep numeric entries, when `require` reloads a module, and which values can use
  `__eq`. [Tables](modules/03-tables/index.md), [strings](modules/04-strings-and-patterns/index.md),
  [closures](modules/05-closures-and-iterators/index.md),
  [modules](modules/06-errors-modules-and-tests/index.md),
  [metatables](modules/07-metatables/index.md), and [memory](modules/12-performance-and-memory/index.md)
- **November 27, 2026.** The C host now checks script loading, error objects, and return types.
  The lab and its key handle integer range and userdata cleanup. The host guidance also
  clarifies large integer IDs across Lua versions and which resource limits need an external
  supervisor. The capstone notes identify the LuaJIT version supplied with LÖVE 11.4.
  [Lua and C](modules/13-lua-and-c/index.md), [Lab 13](modules/13-lua-and-c/lab13.ipynb),
  and [versions and hosts](modules/14-versions-sandboxes-and-hosts/index.md)
- **2026-11-25, [`setup.md`](setup.md) and the
  [final project](assignments/final-project/README.md):** building Lua with hererocks on Linux
  stopped with `readline/readline.h: No such file or directory` when the GNU Readline headers
  weren't installed, because hererocks builds Lua with readline unless told not to. `setup.md`
  now lists the headers, with the command that installs them, and says how to build without
  them. The final project's GitHub Actions workflow now passes `--no-readline`, because GitHub's
  `ubuntu-latest` machines don't have the headers.
