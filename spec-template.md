# Specification Templates

Use these language-agnostic templates during Phases 1, 2, and 4 of `project-spec-discovery`. Keep all working files under `specs/` so multi-turn audits share a single source of truth.

## Directory Layout

```text
specs/
├── 00-project-overview.md   # Architecture map and module status tracker
├── 01-global-rules.md       # Cross-module invariants and shared glossary
├── 02-design-tokens.md      # Unified color, spacing, radius, and typography tokens
├── assets/                  # Annotated UX screenshots (<module>-<state>-annotated.png)
├── modules/
│   └── <module>-spec.md     # Working Audit Draft per module (with tags and citations)
└── FINAL-SPEC.md            # Clean Handoff Spec (generated in Phase 4)
```

## 1. Project Overview Map (`specs/00-project-overview.md`)

```markdown
# Project Overview and Audit Index

## Architecture Summary

- Tech stack and UI framework:
- Default layout unit (e.g., `vp`, `dp`, `px`, `pt`):
- Entry points and lifecycle hooks:
- Routing, navigation, and layout modes:
- Global state stores and event buses:
- Resource and design token locations:
- External boundaries (APIs, persistence, native/platform bridges, third-party SDKs):

## Cross-Cutting Risks and Implicit Coupling

| Risk / Pattern | Location | Impact on Refactoring | Confidence |
| --- | --- | --- | --- |
| Example: Global event bus for auth expiry | `src/utils/bus.ts:14` | Hidden cross-screen side effects | `[INFERRED]` |

## Module Audit Tracker

| # | Module / Screen / Component Group | Key Files | Status | Open Questions |
| --- | --- | --- | --- | --- |
| 1 | App Shell & Layout Modes | `src/shell/*` | `PENDING` | 0 |
| 2 | Core Flow A | `src/features/a/*` | `PENDING` | 0 |

## Suspected Dead Code or Unreachable Routes

- `path/to/file`: Reason suspected unused `[UNKNOWN]` `[TBD]`
```

## 2. Global Rules and Glossary (`specs/01-global-rules.md`)

```markdown
# Global Rules and Glossary

## Glossary

| Term | Code Symbol / Class | Definition |
| --- | --- | --- |
| Example: Compact Mode | `LayoutMode.COMPACT` | Viewport short edge `<= 600vp` |

## Cross-Module Invariants

| Rule | Trigger | Required Behavior | Evidence | Decision |
| --- | --- | --- | --- | --- |
| Modal mutual exclusion | Opening any secondary popover | Close all other open popovers first | `PopupMgr.ts:44` | `[KEEP]` |
```

## 3. Module Working Audit Spec (`specs/modules/<module>-spec.md`)

```markdown
# Module Spec: <Module Name>

- **Status**: `DRAFT` / `LOCKED`
- **Source Files**: `path/to/main`, `path/to/resources`
- **Entry Points**: Routes, deep links, or parent containers mounting this module
- **Dependencies**: Global stores, APIs, native bridges, shared components

## 1. External Contracts and Conflict Precedence

### Inputs / Config (Props)

| Name | Type | Default | Fallback / Edge Behavior | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| `themeMode` | `'light' \| 'dark' \| 'auto'` | `'auto'` | Invalid value falls back to `'auto'` | `Config.ts:12` | `[CONFIRMED]` | `[TBD]` |

### Events / Callbacks and Imperative APIs

| Direction | Name | Payload / Signature | Trigger Condition | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| Outbound Event | `onStateChange` | `(state: State) => void` | Fired after internal state settles | `Main.ts:88` | `[CONFIRMED]` |
| Inbound Command | `collapse()` | `() => void` | Forces collapsed layout | `Controller.ts:45` | `[CONFIRMED]` |

### Parameter and Rule Precedence

- When `A` and `B` conflict: `A` overrides `B` (`file:line`) `[CONFIRMED]` `[TBD]`

## 2. Functional User Flows and Causal Chains

### Flow: <Flow Name>

- **Trigger & Preconditions**:
- **Exact Constants / Thresholds**:
  - Breakpoint: `<= 600vp` (`Layout.ts:31`) `[CONFIRMED]` `[TBD]`
- **End-to-End Causal Chain**:
  1. **UI Trigger**: User taps primary button (`View.ts:52`) `[CONFIRMED]` `[TBD]`
  2. **State Mutation**: Updates `activeTab` in global store (`Store.ts:19`) `[CONFIRMED]` `[TBD]`
  3. **Side Effects**: Syncs to engine and writes `last_tab` to storage (`Engine.ts:74`, `Persist.ts:30`) `[CONFIRMED]` `[TBD]`
  4. **Downstream UI Feedback**: Dismisses open popover and highlights new tab (`Popup.ts:88`) `[CONFIRMED]` `[TBD]`
- **Error & Fallback Handling**:
  - ...

## 3. Visual UX Specification and Annotated Layout

### Annotated Visual Anchor

- **Screenshot**: `../assets/<module>-<state>-annotated.png` (generated via `scripts/annotate_screenshot.py`)
- **Callout Map**: `[1]` Root Container, `[2]` Header Title, `[3]` Action Button

### Exact Dimensions, Spacing, Typography, and Color Table

| Callout | Element | Size & Constraints (W x H) | Spacing & Radius | Light / Dark Color (Token + Hex) | Typography / Icon | States (Normal / Selected / Disabled / Hover) | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[1]` | Root Container | `W: 100%`, `H: 56vp` | `padding: 0 16vp`, `radius: 12vp` | Light: `bg_surface` (`#FFFFFF`), Dark: `#1C1C1E` | - | Shadow on floating mode | `Style.ts:20`, `color.json:8` | `[CONFIRMED]` | `[TBD]` |
| `[2]` | Header Title | `W: flex(1)`, `H: auto` | `marginRight: 8vp` | Light: `#111111`, Dark: `#F5F5F7` | `16fp`, Medium, 1-line ellipsis | 40% opacity when disabled | `Header.ts:42` | `[UNKNOWN]` | `[TBD]` |

## 4. UI State Matrix and Concurrency / Interruption Conflicts

### Six-State Coverage

| Component / Area | Default | Loading | Empty | Error | Disabled | Boundary / Overflow | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Item List | Populated rows | Skeleton shimmer | Empty state | Retry banner | - | Scrollable; safe-area inset | `List.ts:90` |

### Cross-State Concurrency and Interruption Matrix

| Active State / Action | Interrupting Event | Observed Behavior | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- |
| Dragging overlay | Screen rotation / resize | Cancels drag and snaps to nearest edge | `Drag.ts:154` | `[CONFIRMED]` | `[TBD]` |
| Sub-menu open | External command | Dismisses sub-menu before applying command | `Menu.ts:77` | `[INFERRED]` | `[TBD]` |

## 5. Persistence Schema (If Applicable)

| Storage Key | Type & Structure | Default | Scope (Global / Per-Item / Session) | Write Trigger | Evidence | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| `ui_scroll_x` | `number` (vp) | `0` | Global | On scroll end | `Store.ts:61` | `[TBD]` |

## 6. Implicit Logic and Legacy Hack Radar

| Observed Code Behavior | Location | Why It Looks Suspicious | Confidence | Decision |
| --- | --- | --- | --- | --- |
| `setTimeout(..., 300)` before scroll | `List.ts:188` | Likely layout timing workaround | `[INFERRED]` | `[TBD]` |

## 7. Human Verification Questionnaire (3-5 Questions)

1. **[Logic / Precedence]**: In `file:line`, `X` happens when `A` and `B` are both set. Keep (`[KEEP]`) or fix (`[FIX]`)?
2. **[Visual / Dynamic Size]**: Callout `[2]` uses dynamic height. Please provide a Layout Inspector value if exact parity is required.
3. **[Dead Code]**: Branch `Z` appears unreachable. Triggered externally or safe to `[DROP]`?
```

## 4. Clean Handoff Spec (`specs/FINAL-SPEC.md`)

Generate in Phase 4 once all modules are `LOCKED`:

- Strip `[CONFIRMED]`, `[INFERRED]`, `[TBD]`, raw `file:line` audit clutter, and answered questionnaires.
- Exclude `[DROP]` items (summarize them in a brief "Removed Legacy Behaviors" appendix only if useful for QA).
- Include:
  1. Table of Contents
  2. Glossary and Design Tokens (`01-global-rules.md` + `02-design-tokens.md`)
  3. System Overview and External Contracts
  4. Module-by-Module Functional & Annotated UX Specifications (clearly marking planned `[FIX]` improvements versus `[KEEP]` regression baselines)
  5. Global Rules Summary and Remaining Verification Risks (any unresolved `[UNKNOWN]` items)
