# Specification Templates

Use these language-agnostic templates during Phases 1, 2, and 4 of `spec-discovery`. Write everything in clean product, business, and UX language with zero source file paths or internal code symbols.

## Directory Layout

```text
specs/
├── 00-feature-map.md       # Business domain index, covered views, and status tracker
├── 01-global-rules.md      # Business glossary, cross-domain invariants, persistence rules
├── 02-design-tokens.md     # Exact dimensions, spacing, radii, typography, ranges, light/dark colors
├── assets/                 # Annotated UX screenshots (<domain>-<view>-annotated.png)
├── domains/
│   └── <domain>-spec.md    # Working Audit Draft per business domain
└── FINAL-SPEC.md           # Final standalone Business & UX Specification
```

## 1. Feature Map and Audit Index (`specs/00-feature-map.md`)

```markdown
# Feature Map and Audit Index

- **Product / Module Scope**: `<business name of the audited scope>`
- **Default Layout Unit**: `<vp / dp / px / pt>`

## Business Domain Audit Tracker (100% Scope Coverage)

| # | Business Domain | Covered Screens / Popups / Sub-Tools | Visual Status | Status | Open Questions |
| --- | --- | --- | --- | --- | --- |
| 1 | Layout & Display Modes | Expanded, Compact, Floating, Minimized | `[NEEDS_SCREENSHOT]` | `PENDING` | 0 |
| 2 | Core Feature A | Main Panel, Detail Popup, Sub-Menu | `[NEEDS_SCREENSHOT]` | `PENDING` | 0 |
```

## 2. Global Business Rules and Glossary (`specs/01-global-rules.md`)

```markdown
# Global Business Rules and Glossary

## Business Glossary

| Term | Meaning |
| --- | --- |
| Compact Mode | Two-row docked layout activated when viewport short edge `<= 600vp` |

## Cross-Domain Business Invariants

| Rule | Trigger | Required Behavior |
| --- | --- | --- |
| Popup mutual exclusion | Opening any secondary popup | Automatically closes any other open popup |

## Persistence Requirements (Restored After Restart)

| Saved User Data | Restored Behavior | Default | Scope (Global / Per-Document / Session) |
| --- | --- | --- | --- |
| Active tool & parameters | Restores last non-temporary tool and its custom settings | Default primary tool | Global |
```

## 3. Business Domain Spec (`specs/domains/<domain>-spec.md`)

```markdown
# Domain Spec: <Business Domain Name>

- **Status**: `DRAFT` / `LOCKED`
- **Covered Views / Popups**: List every screen, layout mode, popup, menu, and sub-tool covered here

## 1. Integration Capabilities (If Exposed to Host Apps)

| Category | Capability | Options / Default | Conflict Precedence & Edge Behavior |
| --- | --- | --- | --- |
| Config | Dark Mode | `Light` / `Dark` / `Auto` (default `Auto`) | Fixed-dark mode overrides dynamic theme switching |
| Event | Mode Changed | Notifies current display mode | Fired after layout mode settles |
| Action | Force Minimize / Expand | Switches between collapsed and expanded states | Respects last remembered corner position |

## 2. Business Capabilities and User Flows

### Flow: <Flow Name>

- **Entry & Preconditions**:
- **Exact Rules, Ranges & Thresholds**:
  - Viewport short edge `<= 600vp` enters Compact Mode; `> 600vp` enters Horizontal Mode.
- **User-Visible Behavior**:
  1. When the user performs X, the system responds with Y.
  2. Cross-module effect: automatically dismisses any open secondary menu and updates Z.
- **Error & Fallback Behavior**:
  - ...

### Secondary Popups / Menus / Sub-Tools (Expand Every Sub-View)

#### Sub-View: <Popup / Menu Name>

- **Open & Dismiss Rules**:
- **Controls, Options & Exact Ranges**:
  - Slider A: `min = 2`, `max = 10`, `default = 4`
- **Business Rules & Edge Cases**:
  - ...

## 3. Visual UX Specification

### Required Screenshots and Annotated Visuals

- [ ] Main View: `[NEEDS_SCREENSHOT]` (replace with `![Main View](../assets/<domain>-main-annotated.png)` once annotated)
- [ ] Secondary Popup: `[NEEDS_SCREENSHOT]`

### Exact Dimensions, Spacing, Typography, and Colors

| Callout | Element | Size & Constraints (W x H) | Spacing & Radius | Light / Dark Color | Typography / Icon | States (Normal / Selected / Disabled / Hover) |
| --- | --- | --- | --- | --- | --- | --- |
| `[1]` | Root Container | `W: 512vp`, `H: 112vp` | `padding: 0 32vp`, `radius: 32vp` | Light: `#FFFFFF`, Dark: `#1C1C1E` | - | Outer shadow in floating mode |
| `[2]` | Title Label | `W: flex`, `H: auto` `[UNKNOWN]` | `marginRight: 8vp` | Light: `#111111`, Dark: `#F5F5F7` | `16fp`, Medium, 1-line ellipsis | 40% opacity when disabled |

## 4. UI States and Interruption Rules

### Six-State Coverage

| View / Area | Default | Loading | Empty | Error | Disabled | Boundary / Overflow |
| --- | --- | --- | --- | --- | --- | --- |
| Main List | Populated | None | Empty prompt | Fallback | Dimmed | Scrollable with 5vp fade edge |

### Concurrency and Interruption Rules

| Active User Action | Interrupting Event | Required Behavior |
| --- | --- | --- |
| Dragging floating panel | Screen rotation or resize | Cancels drag and snaps panel to nearest valid edge |

## 5. Verification Questions and Screenshot Requests (Draft Only)

1. **[Screenshots Needed]**: Please upload screenshots for: (a) Main View, (b) Secondary Popup (or confirm `[VISUAL_SKIPPED]` to waive visuals).
2. **[Business Confirmation]**: Currently, when X happens, the system does Y (`[INFERRED]` `[TBD]`). Should the rewrite keep this behavior, fix it, or remove it?
```

## 4. Final Business & UX Specification (`specs/FINAL-SPEC.md`)

Generate once **100%** of domains in `00-feature-map.md` are `LOCKED`:

- Zero source file paths, zero internal code symbols, zero review tags (`[INFERRED]`, `[TBD]`, `[NEEDS_SCREENSHOT]`), and no answered questionnaires.
- Include:
  1. Table of Contents
  2. Product Overview & Business Glossary
  3. Integration Capabilities (if applicable)
  4. Domain-by-Domain Business & Annotated UX Specifications (with embedded `assets/*.png` images and clear notes where planned rewrite behavior fixes legacy defects)
  5. Global Business Rules, Persistence Requirements, and Design Tokens
