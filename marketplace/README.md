# FPL Skill — Skills Hub package

This directory contains the marketplace compatibility package for [skills-hub.ai](https://skills-hub.ai/).

## Version boundary

- `marketplace/SKILL.md` is the marketplace-facing package and uses version `1.0.0`.
- The repository root `SKILL.md`, `VERSION`, Python package metadata, and release manifests describe the upstream project release `2.1.0-rc1`.
- The marketplace wrapper does not replace or downgrade the upstream contract. The upstream repository remains the source of truth for implementation, safety behavior, and release integrity.

## Package contents

- `SKILL.md` — marketplace entrypoint and agent instructions.
- This README — packaging, provenance, and validation notes.

The wrapper is intentionally outside `MANIFEST.v2.json`'s canonical file set. Marketplace-only documentation changes therefore do not change the upstream release hash or require resealing the upstream release manifests. Do not add these files to the canonical manifest as part of a marketplace packaging change.

## Metadata contract

The entrypoint uses the documented skills-hub skill metadata:

- Required: `name`, `description`.
- Optional metadata used here: `version`, `license`, `category`, `platforms`, and `tags`.

The description is trigger-oriented so an agent can decide when to load the skill. The marketplace version is a string and is intentionally independent of the upstream Python/project release version.

## Local review checklist

Before a marketplace import:

1. Confirm the YAML frontmatter parses and includes `name` and `description`.
2. Confirm the package version is exactly `1.0.0`.
3. Confirm the body preserves the read-only account-write prohibition, evidence boundary, and privacy rules.
4. Confirm no account identifiers, credentials, cookies, manager names, or machine-specific paths are present.
5. Confirm root and package release manifests and `tests/release_hash.json` remain unchanged.

The upstream CI workflow validates the repository release and test suite. It does not by itself validate the hosted skills-hub importer.

## Hosted draft-import procedure

The skills-hub CLI requires an authenticated account to publish or create a draft. Once a maintainer chooses to perform that external action, use the draft option so the import remains unpublished:

```bash
npx @skills-hub-ai/cli login
npx @skills-hub-ai/cli publish marketplace/SKILL.md --draft --github-repo https://github.com/saaedimam/fpl-skill
```

Inspect the resulting draft in skills-hub.ai and verify the imported name, version, category, platforms, tags, and full instruction body. Do not use public visibility or claim marketplace acceptance until that hosted import has been reviewed. No hosted draft import or public publication is performed by repository CI.
