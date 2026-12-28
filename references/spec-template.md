# Specification Templates

Use these language-agnostic templates during Phases 1, 2, and 4 of `spec-discovery`. Keep business/UX specifications clean and isolate old implementation details into `99-legacy-migration-notes.md`.

## Directory Layout

```text
specs/
├── 00-feature-map.md           # Business domain index, 100% file coverage, status tracker
├── 01-global-rules.md          # Business glossary, cross-domain invariants, persistence list
├── 02-design-tokens.md         # Dimensions, spacing, radii, typography, ranges, light/dark colors
├── 99-legacy-migration-notes.md # Isolated appendix: internal state wiring, hacks, bridges, dead code
├── assets/                     # Annotated UX screenshots (<domain>-<view>-annotated.png)
├── domains/
│   └── <domain>-spec.md        # Working Audit Draft per business domain
└── FINAL-SPEC.md               # Clean Handoff Spec (generated only when 100% domains are LOCKED)
```

## 1. Feature Map and File Coverage (`specs/00-feature-map.md`)

```markdown
# Feature Map and Audit Index

- **Target Scope**: `<root directory or repository>`
- **Default Layout Unit**: `<vp / dp / px / pt>`
- **UI Framework & Tech Stack**: `<framework / language>`

## Business Domain Audit Tracker (100% Scope Coverage)

| # | Business Domain | Covered Sub-Views / Popups | Mapped Source Files / Directories | Visual Status | Status | Open Questions |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Layout & Display Modes | Expanded, Compact, Floating, Collapsed | `src/shell/*` | `[NEEDS_SCREENSHOT]` | `PENDING` | 0 |
| 2 | Core Feature A | Main Panel, Detail Popover, Sub-Menu | `src/features/a/*` | `[NEEDS_SCREENSHOT]` | `PENDING` | 0 |

## Unmapped / Suspected Dead Files

| File / Symbol | Reason Suspected Unused | Confidence | Decision |
| --- | --- | --- | --- |
| `src/legacy/old.ts` | No inbound references in target scope | `[UNKNOWN]` | `[TBD]` |
```

## 2. Global Business Rules and Glossary (`specs/01-global-rules.md`)

```markdown
# Global Business Rules and Glossary

## Business Glossary

| Business Term | Code Symbol (Reference) | Meaning |
| --- | --- | --- |
| Compact Mode | `LayoutMode.COMPACT` | Activated when viewport short edge `<= 600vp` |

## Cross-Domain Business Invariants

| Rule | Trigger | Required User/System Behavior | Evidence | Decision |
| --- | --- | --- | --- | --- |
| Popup mutual exclusion | Opening any secondary popup | Automatically closes any other open popup | `PopupMgr.ts:44` | `[KEEP]` |

## Business Persistence Requirements

| Persisted Data | What Restores on Restart | Default | Scope (Global / Per-Item / Session) | Evidence | Decision |
| --- | --- | --- | --- | --- | --- |
| Active tool & parameters | Restores last non-temporary tool and its settings | Primary default tool | Global | `Store.ts:340` | `[KEEP]` |
```

## 3. Business Domain Spec (`specs/domains/<domain>-spec.md`)

```markdown
# Domain Spec: <Business Domain Name>

- **Status**: `DRAFT` / `LOCKED`
- **Covered Views / Popups**: List every screen, panel, popup, and menu covered here
- **Source Files**: `path/to/files`

## 1. External Contracts and Precedence (If Exposed)

| Type | Name | Signature / Type | Default | Fallback / Conflict Precedence | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Config | `themeMode` | `'light' \| 'dark' \| 'auto'` | `'auto'` | Fixed dark flag overrides `themeMode` | `Config.ts:12` | `[CONFIRMED]` | `[TBD]` |
| Event | `onModeChange` | `(mode) => void` | - | Emitted after layout mode settles | `Shell.ts:88` | `[CONFIRMED]` | `[TBD]` |

## 2. Business Capabilities and User Flows

Write in clear product/business language (no internal framework plumbing; put internal state/hack details in `99-legacy-migration-notes.md`).

### Capability / Flow: <Name>

- **Entry & Preconditions**:
- **Exact Rules, Ranges & Thresholds**:
  - Breakpoint: `<= 600vp` (`Layout.ts:31`) `[CONFIRMED]` `[TBD]`
- **User-Visible Behavior**:
  1. When user does X, system responds with Y (`View.ts:52`) `[CONFIRMED]` `[TBD]`
  2. Cross-module side effect: automatically updates Z (`Sync.ts:74`) `[CONFIRMED]` `[TBD]`
- **Error & Edge Behavior**:
  - ...

### Secondary Popups / Sub-Panels (Expand Every Sub-View)

#### Popup / Menu: <Sub-View Name>

- **Trigger & Dismiss Rules**:
- **Controls, Options & Exact Ranges**:
  - Control A: `min=2`, `max=10`, `default=4` (`Consts.ts:18`) `[CONFIRMED]` `[TBD]`
- **Special Rules**:
  - ...

## 3. Visual UX Specification

### Required Screenshots and Annotated Visuals

- [ ] Default / Main View: `[NEEDS_SCREENSHOT]` (replace with `![Default View](../assets/<domain>-default-annotated.png)` once annotated)
- [ ] Secondary Popup / Alternate Mode: `[NEEDS_SCREENSHOT]`

### Exact Dimensions, Spacing, Typography, and Colors

| Callout | Element | Size & Constraints (W x H) | Spacing & Radius | Light / Dark Color (Token + Hex) | Typography / Icon | States (Normal / Selected / Disabled / Hover) | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[1]` | Root Container | `W: 512vp`, `H: 112vp` | `padding: 0 32vp`, `radius: 32vp` | Light: `#FFFFFF`, Dark: `#1C1C1E` | - | Outer shadow on floating mode | `Style.ts:20` | `[CONFIRMED]` | `[TBD]` |
| `[2]` | Dynamic Label | `W: flex(1)`, `H: auto` | `marginRight: 8vp` | Light: `#111111`, Dark: `#F5F5F7` | `16fp`, Medium | 40% opacity when disabled | `Header.ts:42` | `[UNKNOWN]` | `[TBD]` |

## 4. UI State Coverage and Concurrency Rules

### Six-State Coverage

| Area / View | Default | Loading | Empty | Error | Disabled | Boundary / Overflow | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Main List | Populated | None (missing) | Empty state | Fallback | Dimmed | Scrollable with fade edge | `List.ts:90` |

### Concurrency and Interruption Rules

| Active User Action | Interrupting Event | Required Business Behavior | Evidence | Confidence | Decision |
| --- | --- | --- | --- | --- | --- |
| Dragging panel | Screen resize / rotation | Cancels drag and snaps to nearest edge | `Drag.ts:154` | `[CONFIRMED]` | `[TBD]` |

## 5. Human Verification and Screenshot Requests (3-5 Items)

1. **[Visual Screenshots Required]**: Please upload screenshots for: (a) Main View, (b) Secondary Popup (or confirm `[VISUAL_SKIPPED]` if visuals are not needed for this domain).
2. **[Business Intent]**: In `file:line`, behavior X occurs. Is this an intended product rule (`[KEEP]`) or a legacy bug (`[FIX]`)?
```

## 4. Isolated Legacy Implementation Notes (`specs/99-legacy-migration-notes.md`)

Keep all old-architecture details here so they never clutter business specs:

```markdown
# Legacy Implementation and Migration Notes

## Internal State Wiring and Global Keys

| Mechanism | Key / Symbol | Location | Migration Note |
| --- | --- | --- | --- |
| Global state key | `exampleKey` | `Shell.ts:47` | Replace with scoped store during rewrite |

## Legacy Hacks, Timing Workarounds, and Suspected Bugs

| Observed Implementation | Location | Risk / Why Suspicious | Confidence | Decision |
| --- | --- | --- | --- | --- |
| `setInterval(..., 500)` polling | `Btn.ts:80` | Check if newer platform offers push listener | `[INFERRED]` | `[KEEP]` (behavior) |

## Platform Bridges, Telemetry, and Dead Code

- List native bridges, analytics/logging hooks, and deprecated storage keys here.
```

## 5. Clean Handoff Spec (`specs/FINAL-SPEC.md`)

Generate only after **100%** of domains in `00-feature-map.md` are `LOCKED`:

- Strip `[CONFIRMED]`, `[INFERRED]`, `[TBD]`, raw `file:line` clutter, and answered questionnaires.
- Exclude `[DROP]` items and internal implementation noise (keep a link to `99-legacy-migration-notes.md` for engineering reference).
- Include:
  1. Table of Contents
  2. Product Overview & Business Glossary
  3. External Contracts (Props / Events / Commands & Precedence)
  4. Domain-by-Domain Business & Annotated UX Specifications (with embedded `assets/*.png` images and clear `[FIX]` callouts where planned behavior differs from legacy)
  5. Global Business Rules, Persistence Requirements, and Design Tokens
