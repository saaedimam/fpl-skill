---
name: fpl
description: >-
  Use when assessing a Fantasy Premier League squad, comparing transfers,
  evaluating captaincy or bench order, reviewing fixtures, or planning across
  multiple Gameweeks. Produces evidence-labelled, read-only decision support;
  account mutations are always refused.
version: "1.0.0"
license: MIT
category: analysis
platforms:
  - CLAUDE_CODE
  - CURSOR
  - CODEX_CLI
tags:
  - fantasy-premier-league
  - fpl
  - football
  - decision-support
---

# FPL Skill — Marketplace Edition 1.0.0

A read-only Fantasy Premier League decision-support skill for managers who want structured, evidence-led analysis rather than guesswork.

Use this skill to assess a squad, inspect fixture context, compare transfer options, evaluate captaincy and bench decisions, and reason about uncertainty over an explicit Gameweek horizon. It separates verified facts from model inference and unresolved information. It does not promise points, rank gains, or predictive accuracy that has not been demonstrated.

## What it helps with

- **Squad assessment:** review squad structure, budget, free transfers, chips, formation, and availability.
- **Fixture analysis:** distinguish single and double fixtures from confirmed blanks, unpublished schedules, missing fixtures, and unknown states.
- **Transfer comparison:** compare keeping the current squad with transfer and hit scenarios over an explicit horizon.
- **Captaincy and bench decisions:** assess expected value, minutes risk, role stability, and downside.
- **Probabilistic forecasts:** interpret distributions and percentiles without confusing the median with the mathematical mean.
- **Evidence review:** prioritize official FPL and Premier League data, preserve source provenance, and surface conflicts.
- **Calibration discipline:** report `NO_TRACK_RECORD_YET` or `INSUFFICIENT_DATA` when actual outcomes or sufficient samples are missing.

## Quick start

Ask the agent to:

- "Assess my current FPL squad and identify its biggest structural risks."
- "Compare these two transfer options over the next four Gameweeks."
- "Evaluate captain and vice-captain candidates using current evidence."
- "Check whether this is a confirmed blank or whether fixtures are not published."
- "Explain the strongest evidence for and against this recommendation."

For a material decision, provide the target Gameweek or horizon and the squad/account state to assess. Use an authoritative source for current account or fixture state when available. Otherwise label the state as user-provided, stale, unknown, or unavailable; never invent it.

## Decision workflow

1. **Verify current state.** Retrieve current fixtures, squad, and event information where available. Record the source and timezone-aware retrieval time.
2. **Build the evidence set.** Prefer official FPL and Premier League information. Keep lower-authority analysis separate and identify conflicts.
3. **Validate the horizon.** Require an explicit target horizon for horizon-dependent comparisons. Do not treat an empty fixture list as proof of a blank Gameweek.
4. **Model uncertainty.** Consider minutes, role, fixtures, injuries, rotation, and evidence quality across the requested Gameweeks.
5. **Compare counterfactuals.** Evaluate the proposed action against keeping the current squad and the best researched alternative.
6. **Explain the decision.** Separate verified facts, model inference, and unknown or conflicted inputs. Withhold comparisons when required inputs are missing, incomplete, stale, or non-finite.

## Safety and limitations

**This skill is advisory and read-only. It cannot submit transfers, lineups, chips, or any other FPL account mutation.** Never send account-state writes. Do not use POST, PUT, DELETE, browser actions, cookies, sessions, injected transports, or signed approvals to change an FPL account. A signed approval or execution mode does not enable writes. Any account-write entrypoint must fail closed.

Predictions are estimates, not guarantees. Passing software tests does not establish predictive competence, calibration, decision uplift, or FPL-winning capability. The wildcard optimizer is a reduced model and does not prove full-rule global optimality. Where outcome evidence is insufficient, say so rather than inventing a track record. Missing actual outcomes must not be replaced with zero.

## Version and provenance

This marketplace package version (`1.0.0`) is distinct from the upstream repository release (`2.1.0-rc1`). This file is a marketplace-facing compatibility wrapper; it does not relabel, downgrade, replace, or modify the upstream release.

Upstream project: https://github.com/saaedimam/fpl-skill

The upstream repository's canonical engineering contract and release manifests remain authoritative for implementation and release integrity. This wrapper is not a replacement for those artifacts and does not authorize Phase 3 or any account mutation.

## Privacy

Do not put personal FPL entry IDs, manager names, session cookies, tokens, credentials, or local filesystem paths into public skill files, prompts, or examples. Resolve account-specific state at runtime and keep private context out of the published package.
