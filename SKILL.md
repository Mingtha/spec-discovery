---
name: spec-discovery
description: Reverse-engineer and document complete business, functional, and UI/UX specifications from messy or legacy codebases before refactoring, regardless of programming language or UI framework (ArkTS, React, Vue, Flutter, SwiftUI, Jetpack Compose, etc.). Use when the user wants to audit a project, clarify all business features and UX specs, extract exact UI dimensions/colors/tokens with annotated screenshots, untangle spaghetti UI components, build a refactoring baseline, or verify undocumented behavior before rewriting code. Do not use for writing refactored implementation code directly or making isolated one-off bug fixes.
---

# Spec Discovery

Read messy or legacy source code (paired with user-supplied screenshots) to produce a clean, complete, **pure business and UI/UX specification document** ready for a ground-up rewrite. Code is only the verification source behind the scenes; the output is a product and UX spec with zero code clutter.

## When to Use

- Preparing to refactor or rewrite a messy, undocumented, or legacy project.
- Producing a complete business and UX specification covering every feature, layout mode, secondary popup, state rule, and visual token.
- Pairing code reading with user-supplied screenshots to establish an unambiguous rewrite baseline.

## Core Principles

1. **Read code, write pure business and UX**: Use source code internally to verify every rule and exact number, but keep the output document 100% business- and user-facing. Do NOT include source file paths (`File.ets:123`), internal class/variable names, framework state plumbing (`AppStorage`, decorators, gesture callbacks, `try-catch`, timers), or legacy-code appendices in the spec document.
2. **Organize by business capability, expand every sub-view**: Structure the spec by product/business domain (e.g., Layout Modes, Core Tools, Color System, Settings, Persistence, Global Rules), never by source filename. Every interactive screen, popup, modal, menu, or sub-tool must be explicitly expanded with its controls, parameter ranges, and rules; never fold sub-views into a parent summary line.
3. **100% scope coverage and continuous progression**: Internally account for every source file and subdirectory in the requested scope so no feature or sub-module is missed. Audit one business domain deeply at a time, and automatically advance to the next `PENDING` domain after each confirmation. Never declare discovery complete while any in-scope domain is `PENDING` or `FINAL-SPEC.md` is missing.
4. **Zero vague quantifiers**: Never write "about N", "threshold", "critical zone", or "varies". Extract exact constants, units (`vp`, `dp`, `px`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`). Mark dynamic or uncertain values `[UNKNOWN]`.
5. **Mandatory visual gate with grid-verified annotations**: Extract exact dimensions, spacing, radii, typography, and light/dark colors from code and resource tables (never eyeball pixels from screenshots). For every UI domain, require annotated screenshots before locking (unless the user explicitly waives visuals via `[VISUAL_SKIPPED]`). Always generate a temporary `--grid` overlay to read normalized coordinates, prefer `pointer` (leader line) or `polygon` for rotated/arc/dense elements, and visually inspect the rendered annotation image to correct any offset before embedding.

## Standard Tags (Working Draft Only)

Use minimal tags during draft review, then strip them in `FINAL-SPEC.md`:

- `[INFERRED]`: Behavior exists in code, but product intent is unclear (possible legacy bug or workaround).
- `[UNKNOWN]`: Value or behavior is dynamically computed or depends on external factors.
- `[TBD]`: Pending user decision (keep / fix / remove).
- `[NEEDS_SCREENSHOT]`: UI domain still needs user screenshot(s) for visual anchoring.
- `[VISUAL_SKIPPED]`: User explicitly confirmed skipping screenshots for this domain.

## Workflow

### Phase 1: Full-Scope Feature Map and Design Tokens

1. Scan **all** files and subdirectories in the requested scope internally so zero features or sub-directories are overlooked. Group all user-facing capabilities into **business feature domains**.
2. Read `references/spec-template.md` and initialize disk files as Single Source of Truth:
   - `specs/00-feature-map.md`: Business domain index, covered sub-views/popups, and audit status tracker (pure business names, no code paths).
   - `specs/01-global-rules.md`: Business glossary, cross-domain business invariants, and business persistence rules.
   - `specs/02-design-tokens.md`: Exact dimensions, spacing, radii, typography, numeric ranges, and light/dark colors.
3. Begin auditing Domain 1 immediately (confirm domain order only if the requested scope itself is ambiguous).

### Phase 2: Deep Domain Audit (Business + UX + Visuals)

Audit one business domain at a time (expanding all of its popups, menus, and sub-views):

1. Re-read `specs/00-feature-map.md` and `specs/01-global-rules.md` to stay consistent across turns.
2. Read `references/ux-ui-checklist.md` and `references/spec-template.md`.
3. Write `specs/domains/<domain>-spec.md` in clean business and UX prose:
   - Business capabilities, user flows, exact rules, ranges, and thresholds.
   - Every secondary popup, modal, menu, and sub-tool expanded with its trigger/dismiss rules, options, defaults, and boundaries.
   - External/host integration capabilities (configuration options, outbound events, inbound commands, and priority rules when options conflict), if the module is a reusable component.
   - Cross-domain interactions and interruption rules described purely in user-visible business terms.
   - Visual UX section: list all **Required Screenshots** (each layout mode, key state, and popup). When screenshots are provided: (a) run `scripts/annotate_screenshot.py --grid` and read normalized coordinates from the grid image, (b) render annotations onto the clean original screenshot using `pointer` (for rotated/arc/small elements), `polygon` (for angled regions), or `box` (for large rectangular containers), (c) open and visually inspect the output image, refining coordinates up to 2 passes if any callout is misaligned, then delete the temporary grid image and embed `![...](../assets/...)`. Tag missing views `[NEEDS_SCREENSHOT]`.
4. Run `scripts/lint_spec.py specs/domains/<domain>-spec.md` to catch vague terms or leaked code paths before presenting the draft.

### Phase 3: Human Verification and Screenshot Request

1. Ask 3 to 5 concise **business-language questions** for `[INFERRED]` / `[UNKNOWN]` items (describe the observed behavior in plain product terms without dumping code paths, asking whether to keep, fix, or drop it).
2. If any UI view is tagged `[NEEDS_SCREENSHOT]`, list the exact screenshots needed (and any dynamic sizes needing Layout Inspector values) and ask the user to supply them or confirm skipping visuals.
3. Wait for user input on the current domain/batch before locking it.

### Phase 4: Lock, Auto-Advance, and Final Business Spec

1. Apply user decisions to `specs/domains/<domain>-spec.md`, annotate any newly provided screenshots using the grid-and-verify workflow, remove dropped behaviors, update `01-global-rules.md`, and mark the domain `LOCKED`.
2. Run `scripts/lint_spec.py specs/domains/<domain>-spec.md --strict`. It must pass with zero `[TBD]`, zero `[NEEDS_SCREENSHOT]`, zero leaked `file:line` references, and embedded visuals (or `[VISUAL_SKIPPED]`).
3. Update `specs/00-feature-map.md`. **If any in-scope domain is still `PENDING`, do NOT declare discovery complete**; report progress (e.g., `Locked 3/7 domains`) and immediately continue auditing the next `PENDING` domain.
4. Once **100%** of in-scope domains are `LOCKED` (verified via `scripts/lint_spec.py specs/00-feature-map.md --strict`), compile `specs/FINAL-SPEC.md`: a clean, standalone business and UX specification with Table of Contents, Glossary, External Capabilities (if applicable), all Business Domains with embedded annotated UX images, Global Rules, Persistence Rules, and Design Tokens, stripped of all review tags.

## Gotchas

- **Leaking source code into business docs**: Never write `HwToolBox.ets:695`, `AppStorage`, `PanGesture`, or `setInterval` in the specification. Translate every code mechanism into what the user or integrating app actually experiences.
- **Blindly guessing screenshot coordinates**: Never estimate coordinates on a blank screenshot or skip inspecting the annotated output. Always read coordinates from `--grid`, use `pointer` for rotated or dense items, and visually verify the output image.
- **Using AI image-gen to edit real screenshots**: Never redraw real UI screenshots with generative image models (they distort real icons, text, and colors). Always overlay annotations losslessly via `scripts/annotate_screenshot.py`.
- **Collapsing sub-views or stopping early**: Expand every popup/menu completely and never declare completion while any in-scope domain remains `PENDING`.
