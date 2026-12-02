# Changelog

Every release of the Register is listed here, newest first. A release ships only when something real changed: a fix, a new example, a new result, a new feature. No empty version bumps.

The version is the one in `.claude-plugin/plugin.json`. How to cut a release: [RELEASING.md](RELEASING.md).

## Unreleased

Everything since the Claude Code plugin (0.1.0). Proposed as 1.0.0.

### Added
- `examples/try_it.py`: a shop agent that keeps only its last 3 steps, run without and with a Register. One second, no API key, no install (#8). GIF in the README (#9).
- `author/card.py`: writes an SVG card of what the Register kept, from an adapter trace, a text file or a published AhaBench run. `--since` limits it to one week (#7).
- `benchmarks/ahabench/code/demo_refusals.py`: replays AhaBench seed 5 without and with the Register from the published runs, no API key (#5).
- README: "How it compares" with Mem0, Graphiti and Letta, from their own READMEs (#6).
- Social preview card for GitHub and link previews (#10). Animated README banner.

## 0.1.0 (2026-11-25)

### Added
- Claude Code plugin: `/plugin marketplace add SamBagetAI/agent-register`, then `/agent-register:write-register` in your project (#2).
- README: the result in one line, and a one-paste install for Claude Code (#1).

## Before the changelog (2026-11-01 to 2026-11-15)

- First results on AhaBench, tau2-bench and Vending Bench. Then Continual Learning Bench (all 6 tasks) and YC-Bench (5 seeds).
- The author: a model writes the Register from a spec of the agent. Mid-run rewrite and Register-only experiments.
- 4 November 2026: the Logbook was renamed the Register.
