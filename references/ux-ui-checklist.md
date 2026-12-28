# Business and UX Audit Checklist

Load this checklist during Phase 2 for every business domain.

## 1. Pure Business & UX Language Check (Zero Code Clutter)

Before presenting any domain spec, verify:

- **No source paths or line numbers**: Do not write `File.ets:123` or directory paths inside the spec document. Use code internally for verification only.
- **No internal implementation jargon**: Do not mention framework decorators, `AppStorage`/Redux keys, singleton maps, gesture-listener method names, `setTimeout`/`setInterval` hacks, or `try-catch` blocks. Describe only what the user or host app observes.
- **Suspected legacy bugs**: If code reveals an odd behavior or defect (e.g., swapped labels, inconsistent colors like `#333333` vs `#323232`), describe the observable behavior in plain business terms, tag `[INFERRED]` `[TBD]`, and ask the user whether to keep, fix, or drop it.

## 2. Secondary UI and Sub-View Completeness Check

Never hide sub-features inside a summary sentence:

- Inventory every dialog, popover, dropdown menu, sheet, tab, and sub-tool owned by the domain.
- For each sub-view, explicitly document: open/dismiss trigger, every visible control or option, exact `min`/`max`/`step`/`default` values, special business rules (e.g., capacity limits, eviction order, first-time onboarding tips), and visual specs.

## 3. Anti-Vagueness Check for Constants and Rules

- **Exact Thresholds & Breakpoints**: Record exact numbers, units (`vp`, `dp`, `px`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`).
- **Numeric Ranges & Limits**: Record `min`, `max`, `step`, `default`, and overflow/eviction rules for every slider, list, or saved collection.
- **Conflict Precedence**: Whenever two modes, settings, or host options can collide, state clearly which one wins and what fallback applies when an option is disabled or invalid.

## 4. Visual UX and Mandatory Screenshot Gate

Follow this source-of-truth hierarchy:

1. **Extract exact values from code and resources**: Pull explicit width, height, constraints, padding, margin, radius, shadow, typography, and light/dark colors from code and resource tables.
2. **Enforce annotated screenshots for UI domains**: List every distinct layout mode, key state, and popup under `Required Screenshots`.
   - When screenshots are provided: run `scripts/annotate_screenshot.py` to add numbered callouts (`1`, `2`, `3`) mapped 1-to-1 to the visual table and embed them in the spec.
   - When screenshots are missing: tag each missing view `[NEEDS_SCREENSHOT]` and explicitly ask the user for them in Phase 3. Never mark a UI domain `LOCKED` without embedded screenshots unless the user explicitly replies to skip (`[VISUAL_SKIPPED]`).
3. **Dynamic sizes**: For dynamically computed sizes (`flex`, `auto`, system default height), mark `[UNKNOWN]` and request a Layout Inspector reading only if exact pixel parity matters. Never eyeball pixels from screenshots.

## 5. Six-State Coverage and Interruption Check

Verify each view handles:

- **Six States**: Default, Loading, Empty, Error, Disabled/Read-Only, and Boundary/Overflow (small/large viewports, orientation, foldables, safe areas, dark mode, RTL, font scaling). Explicitly note missing states.
- **Concurrency & Interruptions**: Overlapping gestures, rapid taps (debounce/throttle), popup mutual exclusion, keyboard/stylus/hardware shortcuts, and system interruptions (resize, rotation, screen lock, app backgrounding, external commands).
- **End-to-End Business Effects**: Internally trace cross-file side effects (`Trigger -> State -> Storage / Engine / Other Views`) so nothing is missed, then write the resulting rule purely in user-visible business terms.
