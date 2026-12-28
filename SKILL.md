---
name: spec-discovery
description: Reverse-engineer and document complete business, functional, and UI/UX specifications from messy or legacy codebases before refactoring, regardless of programming language or UI framework (ArkTS, React, Vue, Flutter, SwiftUI, Jetpack Compose, etc.). Use when the user wants to audit a project, clarify all business features and UX specs, extract exact UI dimensions/colors/tokens with annotated screenshots, untangle spaghetti UI components, build a refactoring baseline, or verify undocumented behavior before rewriting code. Do not use for writing refactored implementation code directly or making isolated one-off bug fixes.
---

# Spec Discovery

Extract clear, complete, business-first functional and UI/UX specifications from messy or legacy codebases so a team can understand the full product and rewrite it cleanly. Code is the verification source; the deliverable is a product and UX specification, not a code-archaeology report.

## When to Use

- Preparing to refactor or rewrite a messy, undocumented, or legacy project.
- Producing a complete business and UX specification covering every feature, layout mode, secondary popup, state rule, and visual token.
- Pairing static code analysis with user-supplied screenshots to build an unambiguous refactoring baseline.

## Core Principles

1. **Business-first, implementation-isolated**: Organize specifications by **business capability / feature domain** (not by source filename). Write main specs in product and UX language describing *what* the system does and looks like. Keep old internal implementation details (state stores, framework decorators, event-bus keys, gesture handlers, polling timers, `try-catch`, telemetry) out of the business narrative; cite `file:line` only in evidence columns and isolate legacy hacks into `specs/99-legacy-migration-notes.md`.
2. **Never collapse secondary UIs**: Every interactive screen, popup, modal, menu, or sub-tool must have its own explicit business rules, parameter ranges, and UX spec. Never fold sub-panels into a parent module with a one-liner and mark them `LOCKED`.
3. **100% scope coverage and continuous progression**: Map every source file and subdirectory in the requested scope to a feature domain (or explicit dead-code list) in Phase 1. Audit one domain deeply at a time, and automatically continue to the next `PENDING` domain after user confirmations. Never declare discovery complete while any in-scope domain is `PENDING` or `FINAL-SPEC.md` is missing.
4. **Zero vague quantifiers**: Never write "about N", "threshold", "critical zone", or "varies". Extract exact constants, units (`vp`, `dp`, `px`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`). Mark dynamic or hidden values `[UNKNOWN]`.
5. **Mandatory visual gate for UI domains**: Extract exact sizes, spacing, radii, typography, and light/dark colors from code and resource tables (never eyeball pixels from screenshots). For every domain with visible UI, require annotated screenshots via `scripts/annotate_screenshot.py` before locking, unless the user explicitly waives visuals (`[VISUAL_SKIPPED]`).

## Standard Tags (Use Consistently)

Confidence tags (one per item):

- `[CONFIRMED]`: Verified in code, resource files, or explicitly confirmed by the user.
- `[INFERRED]`: Code action is clear, but product intent is unclear (magic numbers, timers, workarounds).
- `[UNKNOWN]`: Depends on dynamic layout computation, hidden external factors, or unclear dead code.

Decision tags (one per item):

- `[KEEP]`: Must behave identically after refactoring (regression baseline).
- `[FIX]`: Known defect, token inconsistency, or UX flaw to correct during refactoring.
- `[DROP]`: Obsolete feature, dead code, or superseded workaround to remove.
- `[TBD]`: Pending user decision.

Visual gate tags:

- `[NEEDS_SCREENSHOT]`: UI domain still needs user screenshot(s) for visual anchoring.
- `[VISUAL_SKIPPED]`: User explicitly confirmed skipping screenshots for this domain.

## Workflow

### Phase 1: Full-Scope Feature Map and Token Index

1. Scan **all** files and subdirectories in the requested scope so zero files are missed. Group them by **business feature domain** (for example: External Contracts, Layout Modes, Core Tools/Flows, Secondary Popups/Menus, Settings, Persistence).
2. Read `references/spec-template.md` and initialize disk files as Single Source of Truth:
   - `specs/00-feature-map.md`: Business domain index + 100% file-to-domain coverage table + audit status tracker.
   - `specs/01-global-rules.md`: Business glossary, cross-domain invariants, and business persistence list.
   - `specs/02-design-tokens.md`: Exact dimensions, spacing, radii, typography, ranges, and light/dark colors from code/resources.
   - `specs/99-legacy-migration-notes.md`: Isolated appendix for old internal coupling, storage keys, timers, platform bridges, and dead-code candidates.
3. Begin auditing Domain 1 immediately (or confirm domain order only if scope itself is ambiguous).

### Phase 2: Deep Domain Audit (Business + UX + Visuals)

Audit one business domain at a time (including all its secondary popups, menus, and sub-views):

1. Re-read `specs/00-feature-map.md` and `specs/01-global-rules.md` to prevent cross-turn drift.
2. Read `references/ux-ui-checklist.md` and `references/spec-template.md`.
3. Write `specs/domains/<domain>-spec.md` in clear business and UX language:
   - External contracts (inputs, events, commands) with types, defaults, fallbacks, and conflict precedence.
   - Complete business capabilities, user flows, exact constants, and every secondary popup/panel's options and rules.
   - Cross-file side effects translated into user-visible business rules (putting internal wiring/hacks into `99-legacy-migration-notes.md`).
   - Visual UX section: list all **Required Screenshots** (each layout mode, key state, and popup). If screenshots are provided, run `scripts/annotate_screenshot.py` to save numbered callout images in `specs/assets/` and embed them (`![...](../assets/...)`) above the exact dimension/color table. If screenshots are missing, tag each missing view `[NEEDS_SCREENSHOT]`.
   - Six-state coverage and concurrency/interruption behavior.
4. Run `scripts/lint_spec.py specs/domains/<domain>-spec.md` before presenting the draft.

### Phase 3: Human Verification and Screenshot Request

1. Present a concise **Verification Questionnaire** (3 to 5 high-impact business/intent questions for `[INFERRED]` / `[UNKNOWN]` items).
2. If any UI view is tagged `[NEEDS_SCREENSHOT]`, explicitly list the exact screenshots needed (and any dynamic sizes needing Layout Inspector values) and ask the user to supply them or confirm skipping visuals.
3. Wait for user input on the current domain/batch before locking it.

### Phase 4: Lock, Auto-Advance, and Clean Handoff

1. Apply user answers to `specs/domains/<domain>-spec.md`, annotate any newly provided screenshots with `scripts/annotate_screenshot.py`, update `01-global-rules.md`, and mark the domain `LOCKED`.
2. Run `scripts/lint_spec.py specs/domains/<domain>-spec.md --strict`. It must pass with zero `[TBD]`, zero `[NEEDS_SCREENSHOT]`, and embedded visuals (or `[VISUAL_SKIPPED]`).
3. Update `specs/00-feature-map.md`. **If any in-scope domain is still `PENDING`, do NOT claim discovery is complete**; report progress (e.g., `Locked 3/7 domains`) and immediately continue auditing the next `PENDING` domain.
4. Only after **100%** of in-scope domains are `LOCKED` (verified via `scripts/lint_spec.py specs/00-feature-map.md --strict`), generate `specs/FINAL-SPEC.md`: a clean, business-first specification with Table of Contents, Glossary, External Contracts, all Feature Domains with embedded annotated UX images, Global Rules, and Design Tokens (stripped of review tags and old implementation noise).

## Gotchas

- **Writing code archaeology instead of product specs**: If a section reads like a tour of `AppStorage` keys, lifecycle hooks, or gesture callbacks, rewrite it from the user/caller perspective and move the implementation details to `99-legacy-migration-notes.md`.
- **Silent partial coverage**: Skipping a subdirectory or summarizing a popup in one sentence leaves blind spots that break rewrites. Audit every sub-view and every in-scope directory.
- **Skipping screenshots because code has numbers**: Static constants do not show visual layout, hierarchy, or clipping. Always enforce the Visual Gate for UI domains.
- **Mistaking bugs for specs**: Flag odd legacy behavior as `[INFERRED]` and ask whether to `[KEEP]` or `[FIX]`.
