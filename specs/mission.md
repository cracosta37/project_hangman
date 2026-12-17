# Mission

This document is the normative statement of the project's mission. Where any
other document in the repository conflicts with this one, this document
prevails.

## 1. Purpose

The project SHALL serve two purposes at once:

1. **A playable game.** A complete, enjoyable console Hangman experience:
   multiple players, manual or automatic word selection, difficulty levels,
   and clean, interrupt-safe console interaction.
2. **A reference implementation.** A codebase that demonstrates, in working
   code, the design goals documented in `design-principles.md` — the design
   paradigms, OOP concepts, design patterns, and architectural principles
   the project commits to, now and in subsequent stages (e.g. MVC,
   dependency injection, the Repository pattern, encapsulation, and a
   serious pytest-based test suite). The educational exposition of these
   goals lives in `docs/masterclass` (on the `masterclass_1` branch).

## 2. Target audience

The primary audience of the project SHALL be **casual players**: people who
want to play Hangman with friends. The game SHALL be runnable and enjoyable
without any knowledge of its internal architecture.

Secondary audiences — learners studying the masterclass material and
experienced developers reviewing the design — are served by the codebase and
its documentation. The mission SHALL NOT be shaped around secondary audiences
at the expense of the primary one.

## 3. Non-goals

- The project SHALL NOT require runtime dependencies outside the Python
  standard library (see `tech-stack.md`, §1).
- The project SHALL NOT ship a graphical or web interface in its initial
  scope; the architecture SHALL remain open to such views (see
  `tech-stack.md`, §6).
