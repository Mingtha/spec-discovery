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

## 4. Visual UX and Precision Screenshot Annotation Protocol

Follow this exact workflow for dimensions, colors, and annotated screenshots:

1. **Extract exact values from code and resources**: Pull explicit width, height, constraints, padding, margin, radius, shadow, typography, and light/dark colors from code and resource tables. Never eyeball pixel sizes from screenshots, and never use AI image generation to redraw real UI screenshots.
2. **Grid-assisted coordinate reading (`--grid`)**: Before writing `callouts.json`, run `python3 scripts/annotate_screenshot.py --grid <raw.png> <tmp_grid.png>` and inspect `<tmp_grid.png>` to read accurate `0.0-1.0` normalized coordinates.
3. **Choose the right annotation primitive**:
   - Use **`pointer`** (`{"id": 1, "target": [tx, ty], "badge": [bx, by]}`) for **rotated/angled elements, radial/arc controls, small icons, and dense toolbars**, placing the badge in nearby whitespace with a leader line pointing directly to the element center.
   - Use **`polygon`** (`{"id": 2, "polygon": [[x1,y1], ...]}`) for angled or rotated containers/sectors.
   - Use **`box`** (`{"id": 3, "box": [x1, y1, x2, y2]}`) only for clean, axis-aligned rectangular containers or menu sections.
4. **Mandatory visual self-check and cleanup**: Open and visually inspect the rendered annotated PNG. If any box or pointer misses its target or overlaps text/other badges, adjust `callouts.json` and re-run (up to 2 refinement passes). Delete `<tmp_grid.png>` once verified.
5. **Missing screenshots & dynamic sizes**: Tag missing UI views `[NEEDS_SCREENSHOT]` and request them in Phase 3 (never lock without embedded visuals unless `[VISUAL_SKIPPED]` is confirmed). Mark dynamically computed sizes `[UNKNOWN]` for Layout Inspector verification if exact parity is required.

## 5. Six-State Coverage and Interruption Check

Verify each view handles:

- **Six States**: Default, Loading, Empty, Error, Disabled/Read-Only, and Boundary/Overflow (small/large viewports, orientation, foldables, safe areas, dark mode, RTL, font scaling). Explicitly note missing states.
- **Concurrency & Interruptions**: Overlapping gestures, rapid taps (debounce/throttle), popup mutual exclusion, keyboard/stylus/hardware shortcuts, and system interruptions (resize, rotation, screen lock, app backgrounding, external commands).
- **End-to-End Business Effects**: Internally trace cross-file side effects (`Trigger -> State -> Storage / Engine / Other Views`) so nothing is missed, then write the resulting rule purely in user-visible business terms.
