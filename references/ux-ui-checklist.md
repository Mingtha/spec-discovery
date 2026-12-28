# Business, UI/UX, and Legacy Audit Checklist

Load this checklist during Phase 2 for every business domain.

## 1. Business-First Separation Check

Before presenting a domain spec, audit your prose:

- **Describe behavior from the user and caller perspective**: Say "When the user drags past the edge, the panel collapses into a corner pill" instead of "PanGesture.onActionUpdate calls expandedOverLimit() and sets doShowMinTool=true".
- **Isolate internal plumbing**: Move framework state keys (`AppStorage`, Redux, MobX), singleton maps, gesture-listener wiring, `setTimeout`/`setInterval` hacks, `try-catch` fallbacks, and telemetry hooks into `specs/99-legacy-migration-notes.md`. Keep only `file:line` in the Evidence column of business tables.

## 2. Secondary UI and Sub-View Completeness Check

Never hide sub-features inside a summary line:

- Inventory every dialog, popover, dropdown menu, sheet, tab, and sub-tool owned by the domain.
- For each sub-view, explicitly document: trigger/dismiss rule, every visible control or option, exact min/max/step/default values, special business rules (e.g., max favorites, eviction policy, first-time onboarding tips), and visual layout.

## 3. Anti-Vagueness Check for Constants and Rules

- **Exact Thresholds & Breakpoints**: Record exact numbers, units (`vp`, `dp`, `px`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`).
- **Numeric Ranges & Limits**: Record `min`, `max`, `step`, `default`, and overflow/eviction rules for every slider, list, or cache.
- **Contract Precedence**: Whenever two config flags, props, or modes can collide, check branch order and record which wins plus invalid-input fallbacks.

## 4. Visual UX and Mandatory Screenshot Gate

Follow this source-of-truth hierarchy:

1. **Code & Resource Tables (Exact Values)**: Extract explicit width, height, constraints, padding, margin, radius, shadow, typography, and light/dark colors from code and resource files. Mark `[CONFIRMED]`.
2. **Annotated Screenshots (Mandatory for UI Domains)**: List every distinct layout mode, key state, and popup under `Required Screenshots`.
   - If screenshots are available: run `scripts/annotate_screenshot.py` to add numbered callouts (`1`, `2`, `3`) mapped 1-to-1 to the visual table and embed them in the spec.
   - If screenshots are missing: tag each missing view `[NEEDS_SCREENSHOT]` and explicitly ask the user for them in Phase 3. Never mark a UI domain `LOCKED` without embedded screenshots unless the user explicitly replies to skip (`[VISUAL_SKIPPED]`).
3. **Runtime / Inspector Fallback**: For dynamically computed sizes (`flex`, `layoutWeight`, `auto`, system defaults), mark `[UNKNOWN]` and ask for a Layout Inspector value only when exact pixel parity matters. Never eyeball pixels from screenshots.
4. **Token Inconsistency Spotting**: Flag near-duplicate hardcoded colors or spacings (e.g., `#333333` vs `#323232`) as `[INFERRED]` so the user can decide whether to normalize (`[FIX]`).

## 5. Six-State Coverage and Concurrency Check

Verify each view handles:

- **Six States**: Default, Loading, Empty, Error, Disabled/Read-Only, and Boundary/Overflow (small/large viewports, orientation, foldables, safe areas, dark mode, RTL, font scaling). Explicitly note missing states.
- **Concurrency & Interruptions**: Overlapping gestures, rapid taps (debounce/throttle), popup mutual exclusion, keyboard/stylus/hardware shortcuts, and system interruptions (resize, rotation, screen lock, app backgrounding, external commands).
- **Hidden Cross-File Side Effects**: Trace `Trigger -> State Change -> External/Engine/Storage Side Effect -> Downstream UI Update` across files, then express the resulting rule in plain business language.
