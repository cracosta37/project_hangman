# Tech Stack

This document is the normative definition of the technologies the project
SHALL use. Any addition, removal, or substitution of a technology requires a
prior change to this document.

## 1. Language and runtime

- The project SHALL be written in **Python 3.10 or newer**.
  Rationale: PEP 604 `X | Y` annotations are used without
  `from __future__ import annotations` in `hangman/model/game.py`.
- The project SHALL have **no runtime dependencies** outside the Python
  standard library. Standard-library modules currently in use: `json`,
  `random`, `string`, `unicodedata`, `pathlib`, `getpass`, `os`, `typing`.

## 2. Data

- Word banks SHALL be stored as **JSON files** under `hangman/data/`.
- `word_bank.json` SHALL be the default word bank; `word_bank_long.json`
  SHALL be retained as an extended bank.

## 3. Testing and static analysis

- **pytest** (with `unittest.mock`) SHALL be the sole testing framework.
- **mypy** SHALL be used for static type checking; a clean run over
  `hangman/` SHALL be a quality gate.

## 4. Linting, formatting, and packaging

- **ruff** SHALL be used as the linter and formatter.
- The project SHALL be packaged with a `pyproject.toml` and SHALL expose a
  `hangman` console entry point.

## 5. Continuous integration

- **GitHub Actions** SHALL run the test suite, the type checker, and the
  linter on every push and pull request to `main`.

## 6. Views

- All user interfaces SHALL be implemented against the `View` contract
  defined in `hangman/view/view_interface.py`.
- The project SHALL NOT commit to a specific alternative view technology
  (GUI or web). Any future view SHALL be admissible provided it implements
  the `View` contract; the choice of technology SHALL be made by a future
  specification.
