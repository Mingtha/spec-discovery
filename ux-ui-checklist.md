# UI/UX, Visual Extraction, and Messy Code Audit Checklist

Load this checklist during Phase 2 whenever auditing UI-heavy modules or tangled legacy codebases.

## 1. Anti-Vagueness Check for Constants and Rules

Before finalizing any rule, verify there are no unquantified placeholders:

- **Exact Thresholds & Breakpoints**: Record exact numbers, units (`px`, `vp`, `dp`, `pt`, `%`, `ms`), and boundary operators (`<` vs `<=`).
- **Numeric Ranges & Limits**: For sliders, steppers, counters, lists, or caches, record `min`, `max`, `step`, `default`, and overflow/eviction rules.
- **Contract Conflicts**: Whenever two config flags, props, or modes can collide, check branch order and record which one wins plus invalid-input fallbacks.

## 2. Visual UX and Design Token Extraction Rules

Follow this strict source-of-truth hierarchy for dimensions, spacing, radii, typography, and colors:

1. **Primary source (Code & Resource Tables)**: Extract explicit width, height, min/max constraints, padding, margin, border radius, shadow/elevation, font size/weight/line-height, and color values from component code and resource files (resolving token references to hex/RGBA for both light and dark themes). Mark `[CONFIRMED]`.
2. **Visual anchoring (`scripts/annotate_screenshot.py`)**: Pair each screen, layout mode, or popup with an annotated screenshot carrying numbered callouts (`1`, `2`, `3`) mapped 1-to-1 to rows in the visual spec table. Use screenshots to verify layout hierarchy and clipping, never to eyeball pixel measurements.
3. **Runtime / Inspector fallback**: When a dimension or color is dynamically computed (`flex`, `layoutWeight`, `auto`, system default height, runtime theme override), do not guess a number. Mark `[UNKNOWN]` and request a Layout Inspector reading only if exact pixel parity is needed.
4. **Inconsistency spotting**: Flag near-duplicate hardcoded values (such as `#333333` vs `#323232` or `13vp` vs `12vp`) as `[INFERRED]` so the user can decide whether to normalize them into design tokens (`[FIX]`).

## 3. End-to-End Causal Chain Check

For every primary user interaction, verify all 4 hops across files:

- **Hop 1 (Trigger)**: Tap, gesture, shortcut, hardware event, or external API call.
- **Hop 2 (State Mutation)**: Local component state, parent two-way binding, global store, or singleton update.
- **Hop 3 (Side Effects)**: Calls to rendering/business engines, network APIs, local persistence, native bridges, or global event bus broadcasts.
- **Hop 4 (Downstream Feedback)**: Listeners in other modules, modal dismissals, focus changes, or state flowing back from an engine/service to update UI controls.

## 4. Six-State UI Completeness Check

Verify how each screen and interactive component handles:

- **Default / Populated**: Normal data, extreme text lengths (truncation, wrapping), and large item counts.
- **Loading**: Initial skeleton/spinner, pull-to-refresh, pagination load-more, and submission spinners.
- **Empty**: Zero-data view, empty search results, and cleared filter states.
- **Error**: Network failure, timeout, permission denied, and partial failure (retry vs. toast vs. silent fail).
- **Disabled / Read-Only**: Visual dimming, tap suppression, and reason display when actions are blocked.
- **Boundary / Overflow**: Small/large viewports, orientation changes, foldables, safe areas/notches, dark mode, and system font scaling.

If a state is missing in code, explicitly mark it as missing rather than omitting it.

## 5. Interaction, Concurrency, and Interruption Check

Check for subtle UX behaviors and overlapping events that commonly break during refactoring:

- **Input & Form UX**: Focus order, keyboard avoidance/dismissal, real-time vs. on-submit validation, unsaved-change exit prompts.
- **Rapid / Concurrent Actions**: Debounce, throttle, duplicate-submit locks, optimistic updates, and failure rollback.
- **Gestures & Scroll**: Nested scrolling, drag-and-drop snap thresholds, swipe actions, long-press menus, hover vs. selected state priority.
- **Hardware & System Events**: Keyboard shortcuts (and focus prerequisites), pointer/touch/stylus differentiation, hardware back interception, peripheral connect/disconnect triggers.
- **Interruptions & Collisions**: Screen resize, orientation flip, screen lock, app backgrounding, or external API commands arriving mid-drag, mid-edit, or while a popup/overlay is open.
- **Overlay & Modal Rules**: Z-index stacking order, mutual exclusion between popups, adaptive anchor/flip direction near viewport edges.

## 6. Messy Code Smell Radar (Flag as `[INFERRED]` or `[UNKNOWN]`)

- **Timing Hacks**: `setTimeout`, `nextTick`, `requestAnimationFrame`, or arbitrary sleep delays used to patch render order or race conditions.
- **Magic Numbers & Hardcoded Strings**: Unexplained pixel offsets, status codes, array indices, or hidden feature flags.
- **Hidden State Coupling**: Global event buses, singletons mutated inside render/build functions, or two-way bindings bouncing updates between parent and child.
- **Silent Failure Paths**: Empty `catch` blocks, swallowed promises, or fallback defaults masking schema changes.
- **Platform / Native Bridges**: Calls into OS APIs, WebView bridges, native modules, or undocumented SDK callbacks.
- **Side-Channel Requirements**: Telemetry/analytics events, exposure logging, or A/B test branches stakeholders still rely on.
