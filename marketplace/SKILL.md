---
name: fpl
description: "Read-only Fantasy Premier League decision-support skill. Produces evidence-labelled squad, transfer, captaincy, fixture-horizon and probabilistic analysis. Account mutations are permanently refused."
version: 1.0.0
status: active
scope: global
season_baseline: 2026/27
parent_release: 2.0.0
upstream_release: 2.1.0-rc1
---

# FPL Skill — Marketplace Edition 1.0.0

A read-only Fantasy Premier League decision-support skill for managers who want structured, evidence-led analysis instead of guesswork.

Use this skill to inspect a squad, understand upcoming fixtures, compare transfer options, evaluate captaincy, and reason about uncertainty across multiple Gameweeks. It separates verified facts from model inference and unresolved information, and it does not promise points, rank gains, or predictive accuracy that has not been demonstrated.

## What it helps with

- **Squad assessment:** inspect squad structure, budget, free transfers, chips, formation and availability.
- **Fixture analysis:** distinguish singles, doubles, blanks, unpublished schedules and unknown fixture states.
- **Transfer comparison:** compare keep, transfer and hit scenarios across an explicit horizon.
- **Captaincy and bench decisions:** assess expected value, minutes risk, role stability and downside.
- **Probabilistic forecasts:** interpret distributions and percentiles without confusing the median with the mathematical mean.
- **Evidence review:** prioritize official FPL data, preserve source provenance and surface conflicts.
- **Calibration discipline:** report `NO TRACK RECORD YET` or `INSUFFICIENT_DATA` when actual outcomes or sufficient samples are missing.

## Quick start

Ask the agent to:

- "Assess my current FPL squad and identify the biggest structural risks."
- "Compare these two transfer options over the next four Gameweeks."
- "Evaluate captain and vice-captain candidates using current evidence."
- "Check whether this is a confirmed blank or whether fixtures are not published."
- "Explain the strongest reasons for and against this recommendation."

For a material decision, provide the target Gameweek or horizon and the squad/account state you want assessed. Account-specific data must be retrieved from an authoritative source or clearly marked as user-provided.

## Decision workflow

1. **Verify current state.** Retrieve current fixtures, squad and event information where available. Record retrieval time and source.
2. **Build the evidence set.** Prefer official FPL / Premier League information. Keep lower-authority analysis separate.
3. **Model the horizon.** Consider minutes, role, fixtures, injuries, rotation and uncertainty across the requested Gameweeks.
4. **Compare counterfactuals.** Evaluate the proposed action against keeping the current squad and the best researched alternative.
5. **Explain the decision.** Separate verified facts, model inference, and unknown or conflicted inputs.
6. **Preserve uncertainty.** Withhold comparisons when required inputs are missing, incomplete or non-finite.

## Safety and limitations

**This skill is advisory and read-only. It cannot submit transfers, lineups, chips or any other account mutation.** Account-write entrypoints fail closed before transmission. A signed approval, execution mode, cookie, session or injected transport does not enable writes.

Predictions are estimates, not guarantees. Passing software tests does not establish predictive competence, calibration, decision uplift or FPL-winning capability. The wildcard optimizer is a reduced model and does not prove full-rule global optimality. Where outcome evidence is insufficient, the skill must say so rather than inventing a track record.

## Version and provenance

This marketplace package version (`1.0.0`) is distinct from the upstream repository release (`2.1.0-rc1`). It is a marketplace-facing compatibility wrapper and does not relabel, downgrade, replace or modify the upstream release.

Upstream project: https://github.com/saaedimam/fpl-skill

The upstream canonical engineering contract and release manifests remain authoritative for code-level implementation and release integrity. This marketplace wrapper must not be treated as a replacement for those artifacts or as authorization to activate Phase 3.

## Privacy

Do not put personal FPL entry IDs, manager names, session cookies, tokens, credentials or local filesystem paths into public skill files. Resolve account-specific state at runtime and keep private context out of the published package.
