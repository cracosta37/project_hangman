# Roadmap

This document is the normative plan for the evolution of the project. Items
SHALL be added, removed, or moved between phases only by a change to this
document. Items that advance a design goal defined in
`design-principles.md` name that goal.

## 1. Shipped (v1.0 — current state)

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

## 2. Next (v1.1)

- [ ] **Packaging** — `pyproject.toml` with a `hangman` console entry point; migrate `pytest.ini` → `[tool.pytest.ini_options]`
- [ ] **Linting & formatting** — `ruff` configured (in `pyproject.toml`) and enforced
- [ ] **CI pipeline** — GitHub Actions running `pytest`, `mypy`, and `ruff` on push/PR
- [ ] **Selectable word bank** — wire up `word_bank_long.json` (CLI flag or config). *Design goal: Factory Method (`design-principles.md` §4.2).*
- [ ] **Configuration externalization** — move the word-bank path and `MAX_HEALTH` into a config file. *Design goal: configuration externalization (`design-principles.md` §5).*
- [ ] **Show used letters** — display the set of already-guessed letters in the console view
- [ ] **License** — add a `LICENSE` file

## 3. Later (v2.x)

- [ ] **Alternative views** — a GUI or web view implementing the `View` contract. *Design goal: Adapter + Factory Method (`design-principles.md` §4.2).*
- [ ] **Score persistence** — session statistics and history across runs. *Design goal: Observer (`design-principles.md` §4.2).*
- [ ] **Richer word banks** — more entries, per-difficulty tuning, categories
- [ ] **Internationalization** — first-class support for accented alphabets (the non-normalized mode already accepts `Ñ Á É Í Ó Ú Ü Ç`). *Design goal: i18n (`design-principles.md` §6).*
- [ ] **Game variants** — timed rounds, scoring rules, team play. *Design goal: Strategy + State (`design-principles.md` §4.2).*
- [ ] **Windows app** — bundle the console game into a standalone `.exe` (e.g. PyInstaller) for non-developer users
