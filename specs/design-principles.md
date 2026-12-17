# Design Principles

This document is the normative statement of the design goals the project
SHALL pursue. It complements `mission.md` (purpose and audience) and
`tech-stack.md` (technologies). Where a design decision in this document
conflicts with `mission.md`, `mission.md` prevails: the design SHALL serve
the primary audience (casual players) first. The educational exposition of
these goals lives in `docs/masterclass` (on the `masterclass_1` branch);
this document is the normative commitment.

Design goals are stated in two tiers:

- **Invariants (SHALL).** Architectural rules that hold at all times and in
  every stage of the project.
- **Demonstration goals (SHOULD).** Specific paradigms, OOP concepts, and
  design patterns the codebase demonstrates in a real context. Each is tied
  to a roadmap stage; a goal is satisfied when the working code shows the
  concept, not when the concept is merely mentioned.

## 1. Invariants

1. **MVC with a strict I/O boundary.** The Model SHALL contain all game
   rules and state and SHALL perform no I/O (no console, no file system).
   All user interaction SHALL flow through the `View` contract.
2. **Dependency injection at the composition root.** Components SHALL
   receive their dependencies through constructors; only `run.py` (the
   composition root) SHALL construct concrete dependencies.
3. **Program to interfaces.** The controller SHALL be typed against the
   `View` contract, never against a concrete view. Any future view SHALL be
   admissible provided it satisfies the contract.
4. **No runtime dependencies outside the standard library** (see
   `tech-stack.md`, §1).
5. **Full type hints.** All public code SHALL be fully type-annotated and
   mypy-clean (see `tech-stack.md`, §3).
6. **Testability as a first-class requirement.** Every component SHALL be
   unit-testable without a console, without files, and without network
   access; the test suite SHALL remain a quality gate (see `tech-stack.md`,
   §3–5).
7. **Playability first.** Where a design choice conflicts with the
   casual-player experience, the simpler, more playable design wins (see
   `mission.md`, §2).

## 2. Design paradigms

- **Object-oriented programming** is the primary paradigm: the domain is
  modeled as collaborating objects (`Game`, `Player`, views, repositories).
- **Functional idioms** in the Model: game rules are expressed as logic over
  state; model methods perform no side effects beyond mutating the game's
  own state, and they return structured results.
- **Procedural composition** at the entry point: `run.py` is a plain script
  that wires objects together and starts the game.
- **Event-driven design** (planned, v2.x): game events (round over, player
  eliminated, game over) SHALL be observable without the Model depending on
  its observers (see §4.2, Observer).

## 3. OOP concepts

The codebase SHALL demonstrate, in working code:

- **Encapsulation** — `Player` exposes `lose_health()` /
  `restore_health()` / `is_alive()` rather than raw health fields; the
  controller reads game state only through `Game` getters; the view
  receives pre-formatted data, not model objects.
- **Abstraction** — the `View` contract abstracts user interaction behind a
  9-method interface; `WordRepository` abstracts the word bank behind a
  difficulty-based API.
- **Composition over inheritance** — components are assembled from injected
  dependencies; the codebase SHALL prefer composition to deep class
  hierarchies.
- **Polymorphism** — any object satisfying the `View` contract is
  substitutable for `ConsoleView` (duck typing, deliberately not an ABC).
- **Single Responsibility** — each class has one reason to change: rules
  (`Game`), identity and health (`Player`), orchestration
  (`GameController`), interaction (`ConsoleView`), word supply
  (`WordRepository`).

Planned: value objects / dataclasses for configuration (roadmap v1.1,
"Configuration externalization") and for game results; immutability where it
fits.

## 4. Design patterns

### 4.1 In use (v1.0)

- **Repository** — `WordRepository` isolates the word bank (a JSON file is a
  private detail); swapping in a database or API touches no other component.
- **Dependency Injection** — the controller receives the view, the constants
  module, and the word repository through its constructor.
- **Structured results** — model methods return result dictionaries (`ok`,
  `repeat`, `correct`, `eliminated`, `game_won`, `game_over`, `winner`) so
  the controller can distinguish recoverable from non-recoverable errors.

### 4.2 Planned (mapped to the roadmap)

- **Strategy** — game variants (timed rounds, scoring rules, team play)
  SHALL be implemented as interchangeable strategy objects rather than
  conditional branches (roadmap v2.x, "Game variants").
- **Observer** — game events (round over, player eliminated, game over)
  SHALL be published to observers (statistics, persistence) without the
  Model importing or depending on them (roadmap v2.x, "Score persistence").
- **State** — the game lifecycle (setup → playing → round over → game over)
  SHALL be modeled as explicit states with defined transitions (roadmap
  v2.x, "Game variants").
- **Factory Method** — creation of views and word sources SHALL go through
  factory points in the composition root, keeping concrete classes out of
  the controller (roadmap v1.1, "Selectable word bank"; v2.x,
  "Alternative views").
- **Adapter** — alternative views (GUI or web) SHALL adapt the `View`
  contract to their technology (roadmap v2.x, "Alternative views").

The `View` contract also supports **Decorator**-style cross-cutting
concerns (e.g. logging, timing) as an extension mechanism; no dedicated
roadmap item is planned for it.

## 5. Architectural principles

- **Model-View-Controller** — the three roles are separated into `model/`,
  `view/`, and `controller/` packages; the Model never performs I/O
  (invariant 1).
- **Separation of concerns** — rules, orchestration, interaction, and data
  supply live in separate packages (`model/`, `controller/`, `view/`,
  `services/`).
- **Dependency inversion** — high-level components (controller, model)
  depend on abstractions (the `View` contract, the repository API), not on
  concrete implementations (invariant 3).
- **Composition root** — `run.py` is the only place where concrete
  dependencies are constructed and wired (invariant 2).
- **Configuration externalization** — tunables (word-bank path,
  `MAX_HEALTH`) SHALL live outside the code (roadmap v1.1, "Configuration
  externalization").

## 6. Related engineering areas

- **Type safety** — full type hints, mypy-clean (invariant 5).
- **Error-handling strategy** — the Model reports errors through structured
  results; the repository raises typed exceptions for operational failures;
  the controller translates both into user-facing messages. This split SHALL
  be preserved.
- **Internationalization** — unicode normalization is optional and explicit;
  accented alphabets are first-class when normalization is disabled (roadmap
  v2.x, "Internationalization").
- **Packaging and distribution** — `pyproject.toml` with a `hangman`
  console entry point (roadmap v1.1, "Packaging").

## 7. Non-goals (anti-patterns)

- The project SHALL NOT use the **Singleton** pattern.
- The project SHALL NOT introduce a pattern for its own sake: every pattern
  in §4.2 SHALL be justified by a concrete feature in the roadmap.
- The project SHALL NOT grow deep inheritance hierarchies; composition and
  the `View` contract are the extension mechanisms.
- Design goals SHALL NOT be shaped around secondary audiences (learners,
  reviewers) at the expense of the primary one (see `mission.md`, §2).
