# Hangman — MVC Console Game (Python)

A console-based, multi-player Hangman game written in Python. Beyond being a
playable game, the project is a **living reference for clean object-oriented
design**: Model-View-Controller architecture, classic design patterns, strict
separation of concerns, and a fully testable codebase.

> **This README is the root specification of the project.** It defines the
> mission, the tech stack, and the roadmap. Any change to the mission, stack,
> or roadmap starts here.

---

## Table of Contents

- [Mission](#mission)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Roadmap](#roadmap)
- [Documentation](#documentation)

---

## Mission

Build a polished, fully testable console Hangman game in Python that serves
two purposes at once:

1. **A game** — a complete, enjoyable Hangman experience: multiple players,
   manual or automatic word selection, difficulty levels, and clean,
   interrupt-safe console interaction.
2. **A reference implementation** — a codebase that demonstrates, in working
   code, the object-oriented principles and engineering practices documented
   in [`docs/masterclass`](https://github.com/CarlosRDeveloper/project_hangman/tree/masterclass_1/docs/masterclass)
   on the `masterclass_1` branch: MVC, dependency injection, the Repository
   pattern, encapsulation, and a serious pytest-based test suite.

The project is also the practice ground for **Spec-Driven Development (SDD)**:
every meaningful change is specified before it is implemented, and the
specifications are versioned alongside the code.

## Features

- **Multi-player, turn-based rounds** — 1 or more named players take turns
  guessing; eliminated players are skipped automatically.
- **Letter and full-word guessing** — after a correct letter guess, a player
  may attempt the full word/phrase for an instant win.
- **Two word sources**
  - *Manual*: a moderator types the secret word/phrase with hidden input
    (`getpass`), so it never appears on screen.
  - *Automatic*: a random word is drawn from a JSON word bank by difficulty
    (`EASY` / `MEDIUM` / `HARD`).
- **Health system** — each player has 7 health points, visualized with an
  8-state ASCII hangman figure.
- **Unicode normalization (optional)** — a setup toggle that strips accents
  (NFD decomposition + diacritic removal) so that guessing `a` matches `á`.
  When disabled, accented letters (`Ñ Á É Í Ó Ú Ü Ç`) are first-class.
- **Session-level no-repeat** — automatic words are never repeated within a
  session; the history can be reset between rounds.
- **Multiple rounds** — replay with the same players and a new word.
- **Robust input handling** — every prompt validates and retries on bad
  input; `Ctrl+C` / EOF exit cleanly and restore the console.
- **Strict word validation** — words/phrases must contain at least two
  letters and only letters, spaces, or hyphens.

## Architecture

The project follows **Model-View-Controller** with a strict I/O boundary:
the Model never touches the console or the file system, and all user
interaction flows through a small, mockable View contract.

```
┌────────────────────────────────────────────────────────────────┐
│                     run.py  (composition root)                 │
│  constructs ConsoleView + WordRepository, injects them with    │
│  the constants module into GameController, calls start()       │
└───────────────────────────────┬────────────────────────────────┘
                                │ dependency injection
                                ▼
┌────────────────────────────────────────────────────────────────┐
│                GameController  (Controller)                    │
│  setup · game loop · guess handling · round/session management │
└──────┬──────────────────────────────────────────┬──────────────┘
       │ delegates rules, reads state             │ all I/O through
       │ via getters only                         │ the View contract
       ▼                                          ▼
┌──────────────────────────────┐     ┌──────────────────────────────┐
│  Game / Player  (Model)      │     │  View  (interface)           │
│  pure rules & state, no I/O  │     │  9-method contract           │
│  structured result dicts     │     │  └─ ConsoleView (impl)       │
└──────────────────────────────┘     └──────────────────────────────┘
       ▲
       │ words by difficulty, no-repeat
┌──────┴─────────────────────────────┐
│  WordRepository  (Service)         │
│  JSON word bank · validation ·     │
│  normalization · session cache     │
└────────────────────────────────────┘
```

### Components

| Component | File | Responsibility |
|---|---|---|
| `Game` | `hangman/model/game.py` | All game rules and state: word setup, players, letter/word guessing, state transitions, unicode normalization. Returns structured result dictionaries; performs **no I/O**. |
| `Player` | `hangman/model/player.py` | Player identity, health, and the current hangman figure. |
| `View` | `hangman/view/view_interface.py` | The 9-method interaction contract (`display`, `show_title`, `prompt`, `prompt_hidden`, `pause`, `clear`, `show_word`, `show_health`, `get_choice`). |
| `ConsoleView` | `hangman/view/console_view.py` | Console implementation of `View`; hidden input via `getpass`; clean `KeyboardInterrupt`/`EOFError` handling. |
| `GameController` | `hangman/controller/game_controller.py` | Orchestrator: setup flow, turn loop, guess handlers, round/session management. Typed against the `View` interface; all dependencies injected. |
| `WordRepository` | `hangman/services/word_repository.py` | Repository pattern: loads, validates, and normalizes the JSON word bank; serves random words by difficulty; enforces session-level no-repeat. |
| `constants` | `hangman/constants.py` | Externalized configuration: `MAX_HEALTH` and the 8 ASCII hangman figures. |
| `run.py` | `run.py` | Composition root: wires the concrete dependencies together and starts the game. |

### Key design decisions

1. **Strict I/O boundary** — the Model is pure logic and state; it can be
   tested with no console, no files, and no mocks of I/O.
2. **Program to interfaces, not implementations** — `GameController` is typed
   against the `View` interface, never against `ConsoleView`. Any future
   `TkinterView`, `PygameView`, or web view can be substituted transparently.
3. **Duck typing + `NotImplementedError`, not ABC** — the `View` base class
   deliberately uses the looser contract style (any object with the 9 methods
   works, even without inheritance). The test `test_view_is_instantiable`
   freezes this decision: converting `View` into a true ABC would fail the
   suite and force the change to be made on purpose.
4. **Dependency injection at the composition root** — the controller receives
   the view, the constants module, and the word repository through its
   constructor and never constructs them itself.
5. **Repository pattern for data** — "the word bank is a JSON file" is a
   private detail of `WordRepository`; swapping in a database or API touches
   no other component.
6. **Structured results from the Model** — model methods return dictionaries
   (`ok`, `repeat`, `correct`, `eliminated`, `game_won`, `game_over`,
   `winner`, …) so the controller can distinguish *recoverable* errors (retry
   input) from *non-recoverable* ones (exit the handler).
7. **Encapsulation** — `Player` exposes `lose_health()` / `restore_health()` /
   `is_alive()` instead of raw health fields; the controller reads game state
   only through `Game` getters; the view receives pre-formatted figures, not
   model objects.
8. **Full type hints** — modern generics (`list[str]`, `dict[str, Any]`,
   `set[str]`) throughout, verified with `mypy`.

## Tech Stack

| Layer | Choice | Notes |
|---|---|---|
| Language | **Python 3.10+** | Developed and tested on Python 3.13. (PEP 604 `X | Y` annotations are used without `from __future__ import annotations` in `hangman/model/game.py`.) |
| Runtime dependencies | **None** | Standard library only: `json`, `random`, `string`, `unicodedata`, `pathlib`, `getpass`, `os`. |
| Data | **JSON word banks** | `hangman/data/word_bank.json` (default) and `word_bank_long.json` (extended). |
| Testing | **pytest** + `unittest.mock` | 162 tests: unit (per component) + integration (entrypoint via `runpy`). |
| Static analysis | **mypy** | Type-narrowing asserts in the controller; clean run is a quality gate. |
| Packaging | *none yet* | See [Roadmap](#roadmap). |

## Project Structure

```
project_hangman/
├── run.py                          # Composition root / entrypoint
├── pytest.ini                      # pytest configuration (pythonpath = .)
├── hangman/
│   ├── __init__.py
│   ├── constants.py                # MAX_HEALTH, ASCII hangman figures
│   ├── controller/
│   │   └── game_controller.py      # GameController
│   ├── model/
│   │   ├── game.py                 # Game (rules & state, no I/O)
│   │   └── player.py               # Player (identity & health)
│   ├── services/
│   │   └── word_repository.py      # WordRepository (Repository pattern)
│   ├── view/
│   │   ├── view_interface.py       # View (9-method contract)
│   │   └── console_view.py         # ConsoleView
│   └── data/
│       ├── word_bank.json          # Default word bank (EASY/MEDIUM/HARD)
│       └── word_bank_long.json     # Extended word bank
├── tests/
│   ├── unit/
│   │   ├── test_game.py
│   │   ├── test_player.py
│   │   ├── test_game_controller.py
│   │   ├── test_console_view.py
│   │   ├── test_view_interface.py
│   │   └── test_word_repository.py
│   └── integration/
│       └── test_run.py
└── docs/                           # masterclass_1 branch only (see Documentation)
    └── masterclass/                # Educational reference
```

## Getting Started

### Requirements

- Python 3.10 or newer (3.13 recommended)
- No runtime dependencies; for development: `pytest` and `mypy`

### Setup

```bash
# clone and enter the repository
git clone <repo-url> project_hangman
cd project_hangman

# create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux

# install development tools
pip install pytest mypy
```

### Run the game

```bash
python run.py
```

### Run the tests

```bash
pytest                          # full suite (unit + integration)
pytest tests/unit               # unit tests only
pytest tests/integration        # integration tests only
```

### Type-check

```bash
mypy hangman
```

## Roadmap

The roadmap is part of the root specification: items are added or removed
through the project's Spec-Driven Development process, and each completed item
is checked off in the same commit that closes its spec.

### Shipped (v1.0 — current state)

- [x] Core MVC architecture with a strict I/O boundary
- [x] Multi-player turn-based rounds with elimination
- [x] Letter and full-word guessing
- [x] Manual word entry (hidden input) and automatic selection by difficulty
- [x] Optional unicode accent normalization
- [x] Session-level no-repeat with reset between rounds
- [x] Multiple rounds with the same players
- [x] Clean `Ctrl+C` / EOF interrupt handling
- [x] Full type hints, mypy-clean
- [x] Constructor injection of all controller dependencies (view, constants, word repository)
- [x] Controller typed against the `View` interface; view receives pre-formatted figures
- [x] Unit + integration test suite (162 tests)

### Next (v1.1)

- [ ] **CI pipeline** — GitHub Actions running `pytest` and `mypy` on push/PR
- [ ] **Packaging** — `pyproject.toml` with a `hangman` console entry point
- [ ] **Selectable word bank** — wire up `word_bank_long.json` (CLI flag or config)
- [ ] **Configuration externalization** — move the word-bank path and `MAX_HEALTH` into a config file
- [ ] **License** — add a `LICENSE` file

### Later (v2.x)

- [ ] **Alternative views** — GUI (Tkinter/Pygame) or web view; the architecture already supports it
- [ ] **Score persistence** — session statistics and history across runs
- [ ] **Richer word banks** — more entries, per-difficulty tuning, categories
- [ ] **Internationalization** — first-class support for accented alphabets (the non-normalized mode already accepts `Ñ Á É Í Ó Ú Ü Ç`)
- [ ] **Game variants** — timed rounds, scoring rules, team play

## Documentation

The `docs/masterclass/` folder — which lives on the
[`masterclass_1` branch](https://github.com/CarlosRDeveloper/project_hangman/tree/masterclass_1/docs/masterclass)
and is not part of `main` — contains the educational reference that this
codebase implements: a six-section masterclass with worked examples taken
from this very project:

| Section | Topic |
|---|---|
| [`section_1.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_1.md) | Software Architecture & Paradigms (MVC, SoC, DI, interfaces) |
| [`section_2.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_2.md) | OOP Principles (encapsulation, abstraction, SRP, cohesion/coupling) |
| [`section_3.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_3.md) | Design Patterns (Repository, Factory Method, State Management) |
| [`section_4.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_4.md) | Data Handling & Input Processing (unicode, validation, no-repeat, config) |
| [`section_5.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_5.md) | Testing & Pytest (fixtures, parametrization, mocking, exceptions, integration) |
| [`section_6.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/section_6.md) | Python Best Practices (type hints, pathlib, getpass, interrupts) |
| [`_study_guide.md`](https://github.com/CarlosRDeveloper/project_hangman/blob/masterclass_1/docs/masterclass/_study_guide.md) | Condensed study guide covering all six sections |
