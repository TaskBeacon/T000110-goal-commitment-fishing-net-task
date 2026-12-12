# CHANGELOG

All notable changes to `T000110-goal-commitment-fishing-net-task` are documented here.

## Unreleased

- Added persistence rate, synthetic profile checks and timeout regression tests.
- Record session provenance and the common controller seed. Reject infeasible schedules.
- Keep negative bars clear of icons, hide zero bars and clarify response onset and remaining counts.

## [0.1.0] - 2026-08-29

### Added

- Literature-derived Fishing-Net state machine with initial, persistence, abandonment, timeout, and goal-completion outcomes.
- Deterministic cross-trial offer generator matching the cited Gaussian walks, jump probabilities, jump magnitudes, and net-size range.
- Reference-aligned seafood icons, proportional positive/negative offer bars, current-net display, remaining-trial counter, and one-point completion rule.
- Human, QA, scripted-simulation, and sampler-simulation profiles.
- Reference bundle, parameter/stimulus mappings, paradigm logic audit, and controller tests.

### Changed

- Replaced all generic scaffold trial logic and participant text with the provided Nature Human Behaviour protocol.

