---
name: project-spec-discovery
description: Reverse-engineer and document complete functional, architectural, and UI/UX specifications from messy or legacy codebases before refactoring, regardless of programming language or UI framework (ArkTS, React, Vue, Flutter, SwiftUI, Jetpack Compose, etc.). Use when the user wants to audit a project, clarify all features and UX specs, extract exact UI dimensions/colors/tokens with annotated screenshots, untangle spaghetti UI components, build a refactoring baseline, or verify undocumented behavior before rewriting code. Do not use for writing refactored implementation code directly or making isolated one-off bug fixes.
---

# Project Spec Discovery

Extract verified functional, architectural, and UI/UX specifications from complex or messy codebases to establish an unambiguous refactoring baseline. This workflow prioritizes code evidence, exact constants, causal tracing, and visual anchors over speculation.

## When to Use

- Preparing to refactor or rewrite a messy, undocumented, or legacy project.
- Mapping out all features, external contracts, user flows, state transitions, and UI/UX visual specs across many components.
- Extracting exact UI dimensions, spacing, colors, typography, and annotated visual layouts from code, resource files, and screenshots.
- Untangling implicit side effects, concurrency conflicts, persistence schemas, and historical workarounds before designing a new architecture.

## Core Principles

1. **Evidence first, zero speculation**: Every rule or visual value must cite its source (`file_path:line`, resource key, or user/inspector input). Never invent product intent to explain confusing code.
2. **Zero vague quantifiers**: Never write "about N", "threshold", "critical zone", or "varies". Extract exact constants, units (`px`, `vp`, `dp`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`). Mark dynamic or hidden values `[UNKNOWN]`.
3. **Code for exact numbers, screenshots for visual truth**: Extract dimensions, spacing, radii, and color tokens from source code and resource tables. Never eyeball pixel sizes or hex codes from screenshots; use `scripts/annotate_screenshot.py` to add numbered callouts (`1`, `2`, `3`) as visual anchors.
4. **Trace end-to-end causal chains**: For every core interaction, trace `Trigger -> State Mutation -> Side Effects (Event Bus / Engine / Storage / Network) -> Downstream UI Feedback` across files so hidden coupling never slips through.
5. **Disk as Single Source of Truth**: Persist specs in a workspace `specs/` directory (`00-project-overview.md`, `01-global-rules.md`, `02-design-tokens.md`, `modules/<name>.md`, `assets/`) and re-read index and global rules before each new module to prevent multi-turn drift.

## Standard Tags (Use Consistently)

Confidence tags (one per item):

- `[CONFIRMED]`: Verified in code, resource files, or explicitly confirmed by the user.
- `[INFERRED]`: Code action is clear, but product intent is unclear (magic numbers, arbitrary timers, redundant updates).
- `[UNKNOWN]`: Depends on dynamic layout computation, hidden external factors, or unclear dead code.

Decision tags (one per item):

- `[KEEP]`: Must behave identically after refactoring (regression baseline).
- `[FIX]`: Known defect, token inconsistency, or UX flaw to correct during refactoring.
- `[DROP]`: Obsolete feature, dead code, or superseded workaround to remove.
- `[TBD]`: Pending user decision.

## Workflow

### Phase 1: Scope, Skeleton, and Token Index

1. Map project structure, entry points, routing/layout modes, external contracts, global stores, event buses, persistence stores, and platform bridges.
2. Locate resource and design token files (colors, dimensions, typography, icons) and initialize `specs/02-design-tokens.md` and `specs/01-global-rules.md`.
3. Read `references/spec-template.md` and write `specs/00-project-overview.md`, flagging suspected dead code or unreachable routes.
4. Propose a module audit order (shell/layout -> primary flows -> shared UI components -> secondary modules) and confirm the starting module with the user.

### Phase 2: Module Audit and Visual Spec Extraction

Audit one bounded module per iteration:

1. Re-read `specs/00-project-overview.md` and `specs/01-global-rules.md` to stay aligned with previously locked conventions and units.
2. Read `references/ux-ui-checklist.md` before auditing UI-heavy modules.
3. Read `references/spec-template.md` and write `specs/modules/<module>-spec.md` covering:
   - External contracts (inputs/config, events, imperative APIs) with types, defaults, fallbacks, and conflict precedence.
   - Core user flows with exact constants and end-to-end causal chains across files.
   - Annotated UX visuals: when screenshots are provided, run `scripts/annotate_screenshot.py` to generate numbered callout images in `specs/assets/`, paired with exact dimensions, spacing, radii, typography, and light/dark color tables.
   - Six-state UI coverage, cross-state concurrency/interruption matrix, persistence schema, and legacy hack radar.
4. Run `scripts/lint_spec.py specs/modules/<module>-spec.md` to catch vague quantifiers, missing tags, or unverified `LOCKED` items before presenting the draft.

### Phase 3: Blind-Spot Surfacing and Human Verification

1. Collect high-impact `[INFERRED]` and `[UNKNOWN]` items into a concise **Verification Questionnaire** (3 to 5 concrete questions).
2. For visual specs marked `[UNKNOWN]` (dynamic layouts, runtime overrides, animation/gesture feel), request a screenshot, short recording, or Layout Inspector reading rather than guessing.
3. Wait for the user's answers before locking the module.

### Phase 4: Spec Lock and Dual-View Handoff

1. Apply user clarifications to `specs/modules/<module>-spec.md`, upgrade resolved items to `[CONFIRMED]`, record `[KEEP]`/`[FIX]`/`[DROP]`, append any newly discovered cross-module rules to `specs/01-global-rules.md`, and mark the module `LOCKED`.
2. Re-run `scripts/lint_spec.py specs/modules/<module>-spec.md --strict` to confirm zero `[TBD]` items remain in a `LOCKED` spec.
3. Repeat Phases 2 to 4 for the next module.
4. Once all target modules are `LOCKED`, maintain two outputs (see `references/spec-template.md`):
   - **Audit Archive (`specs/modules/*.md`)**: Full traceability with `file:line`, confidence tags, and `[DROP]` history.
   - **Clean Handoff Spec (`specs/FINAL-SPEC.md`)**: Publication-ready refactoring specification with Table of Contents, Glossary, Global Rules Summary, Design Tokens, embedded annotated UX images, and clean `[KEEP]`/`[FIX]` requirements stripped of review noise.

## Gotchas

- **Mistaking bugs for specs**: Legacy code often has accidental behavior (race conditions, double fetches, near-duplicate colors like `#333333` vs `#323232`). Flag odd behavior as `[INFERRED]` and ask whether to `[KEEP]` or `[FIX]`.
- **Eyeballing pixels from screenshots**: Never guess exact sizes or hex codes visually. Pull exact values from code and resource tables; defer dynamic sizes to a Layout Inspector.
- **Swallowing the whole repo at once**: Broad summaries miss edge cases and produce vague prose. Lock one bounded module at a time.
- **Missing indirect coupling**: Always trace state writes through event buses, global stores, lifecycle hooks, and two-way bindings into downstream listeners.
