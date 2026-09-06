# Layout Patterns — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> Sushi is a **component library, not a layout system.** It ships no grid, no breakpoints, no section container and no list component. This document records the layout conventions the implementation and the sample app actually demonstrate, and marks clearly where a port must supply its own answer.

---

## 1. What Sushi provides, and what it does not `SOURCE`

| Provides | Does not provide |
|---|---|
| A spacing ramp (`SushiTheme.dimens.spacing`) | A grid system |
| A `pageSide` alias (12 dp) | Breakpoints or adaptive layout helpers |
| `SushiScaffold` (top bar / content / bottom bar slots) | A top app bar, bottom nav or FAB |
| `SushiDivider` (9 types) | A section container or section header |
| `SushiCard` | A list or list-item component |
| `PassThroughBox` | A grid or masonry component |
| Pagers + `SushiIndicator` | A carousel component |
| `Modifier.drawVerticalScrollbar` | Sticky headers, collapsing toolbars |
| — | **Any max content width** |

`INFERRED` — Sushi's position is that layout is the product's job. That is a defensible boundary for a design system, but it means **a Flutter port must add a layout layer**, and this document is the evidence base for what that layer should contain.

---

## 2. Screen margins `SOURCE`

```kotlin
val SushiSpacingPageSide = SushiSpacingBase   // 12.dp
```

**12 dp**, not 16. Tighter than Material (16 dp) and tighter than iOS HIG (16 pt). Consistent with the density thesis in [../principles/design-principles.md §B3](../principles/design-principles.md).

The sample app applies it directly rather than through the alias:

```kotlin
AppTopBar(title, Modifier.padding(
    top = SushiTheme.dimens.spacing.base, start = SushiTheme.dimens.spacing.base,
    end = SushiTheme.dimens.spacing.base, bottom = SushiTheme.dimens.spacing.base
))
LazyVerticalGrid(GridCells.Fixed(2), Modifier.padding(
    start = SushiTheme.dimens.spacing.base, end = SushiTheme.dimens.spacing.base
), horizontalArrangement = Arrangement.spacedBy(SushiTheme.dimens.spacing.base),
   verticalArrangement   = Arrangement.spacedBy(SushiTheme.dimens.spacing.base))
```

`INFERRED` — the observable convention is **12 dp on every edge, and 12 dp between grid cells**. A single value doing the whole job.

Note that no shipped component reads `spacing.pageSide`, `spacing.between`, `spacing.betweenLarge` or `spacing.betweenSmall`. The semantic spacing aliases exist for consumer code and are unused even by the sample.

---

## 3. Content width `SOURCE`

**There is none.** No `widthIn(max = …)` anywhere in the library. The only width constraint in the entire system is the tooltip's `maxWidth = 0.8 × container width`.

`INFERRED` — Sushi is **phone-first**. It targets Android, iOS, desktop, web and WASM, but ships zero breakpoints, zero adaptive helpers and zero width caps. Run it on a 1440 px desktop window and text lines run the full width.

`RECOMMENDED` — a port must add this. A defensible starting point that respects Sushi's density:

```
compact   < 600  dp   →  pageSide 12,  1 column
medium    600–839     →  pageSide 24,  2 columns,  maxContentWidth 720
expanded  ≥ 840       →  pageSide 24,  3 columns,  maxContentWidth 1040
```

Flutter: `LayoutBuilder` + a `SushiBreakpoints` `ThemeExtension`, with `ConstrainedBox(maxWidth:)` centred in the viewport.

---

## 4. Vertical rhythm `INFERRED`

Sushi defines no baseline grid and no section-spacing constant. What the implementation demonstrates:

| Relationship | Observed value | Token |
|---|---|---|
| Within a component (icon ↔ text) | 1–4 dp | `pico` / `nano` / `micro` |
| Between label and sub-label | 2 dp top, 6 dp bottom | `nano` / `mini` |
| Between sibling items in a list | 4 dp | `between` / `micro` |
| Between components | 8–12 dp | `macro` / `base` |
| Between sections | 12 dp | `base` (bottom-sheet sections, grid gaps) |
| Major section break | 8 dp filled band | `SushiDividerType.StraightThick` |

`loose` (24) and `alone` (32) exist in the token set but **no shipped component uses them**. They are reserved for consumer-app section breaks.

Because line height is a fixed `1.2 em` multiplier, vertical text rhythm is a pure function of font size — there is no baseline grid to snap to, and a port must not introduce fixed sp line heights.

`RECOMMENDED` — a defensible reading of the evidence:

```
4  within a component
8  between tightly related components
12 between components / list rows
24 between sections
32 between major regions
```

---

## 5. List patterns `INFERRED`

Sushi has no list component, but the ingredients and their conventions are unambiguous.

### The canonical row

```
┌──────────────────────────────────────────────────────────┐
│ ┌────────┐  Restaurant Name                    ┌───────┐ │
│ │        │  Bold300 / text.primary             │ 4.2 ★ │ │
│ │ image  │  Cuisine · Cuisine                  └───────┘ │
│ │        │  Regular200 / text.secondary                  │
│ └────────┘  ₹300 for two · 25 mins                       │
│             Regular100 / text.tertiary                   │
│  [50% OFF]  ← SushiTag Nano/Tiny                         │
└──────────────────────────────────────────────────────────┘
   SushiDivider(Straight, grey.v300)
```

The mechanics:

| Element | Choice |
|---|---|
| Container | `Row` inside `SushiCard`, or a bare `Row` + `SushiDivider` |
| Leading media | `SushiImage` / `SushiMedia`, `contentScale = Crop` (override the `Fit` default) |
| Text block | `Column`, `Modifier.weight(1f)` so it absorbs slack |
| Hierarchy | **size + colour ramp**, not weight — `text.primary` → `secondary` → `tertiary` |
| Trailing | `SushiTag` (rating badge) or `SushiStepper` (quantity) |
| Separation | `SushiDivider(Straight)` at 1 dp `grey.v300`, or card gaps |

### Row separation: divider or card?

Two idioms coexist:

- **Divider list** — a bare `Column`/`LazyColumn` of rows with `SushiDivider(Straight)` between them. Dense; used for settings, option lists, cart lines.
- **Card list** — each row is a `SushiCard` with `spacing.base` gaps. Airier; used for content feeds.

`INFERRED` — divider lists dominate in dense contexts because `SushiCard`'s default elevation is 0, so a card list without gaps would be indistinguishable from a divider list anyway.

---

## 6. Grids `SOURCE`

The only grid in the repository is in the sample app:

```kotlin
LazyVerticalGrid(
    GridCells.Fixed(2),
    horizontalArrangement = Arrangement.spacedBy(spacing.base),   // 12
    verticalArrangement   = Arrangement.spacedBy(spacing.base),   // 12
)
```

Two columns, 12 dp gutters, 12 dp page margins, `fillMaxWidth().height(50.dp)` cells.

`INFERRED` — the convention is **the gutter equals the page margin (12 dp)**, which makes the grid optically continuous with the screen edge. Simple and worth keeping.

---

## 7. Horizontal scrolling `INFERRED`

Two distinct patterns, and choosing between them matters:

| Pattern | Component | When |
|---|---|---|
| **Peeking carousel** | `SushiHorizontalPager` + `contentPadding` + `PageSize.Fixed` + `SushiIndicator` | discrete pages the user should page through — banners, promos |
| **Free scroll rail** | `LazyRow` with `contentPadding` and `Arrangement.spacedBy` | a continuous list — categories, filter chips, "order again" |

The pager's default is **`SnapPosition.Start`**, not `Center` — pages align to the leading edge, which is exactly what a peeking carousel needs, and which is why `contentPadding` produces the peek rather than off-centre pages.

For a filter-chip rail: `LazyRow(contentPadding = PaddingValues(horizontal = spacing.base), horizontalArrangement = Arrangement.spacedBy(spacing.macro))` of `SushiTag(type = CapsuleOutline, onClick = …)`.

`RECOMMENDED` — always give a horizontally scrolling rail `contentPadding` equal to the page margin rather than an outer `padding`, so items scroll under the edge instead of being clipped at it.

---

## 8. Media placement `INFERRED`

| Placement | How |
|---|---|
| Leading thumbnail | `SushiImage` in a `Row`, fixed size, `shape = RoundedCornerShape(8)` |
| Full-bleed hero | `SushiImage(contentScale = Crop)` with **no** page padding |
| Text over media | `Box` + `Modifier.foreground(brush = verticalGradient(Transparent → Black))` for legibility |
| Badge over media | `Box` + `SushiTag(size = Nano/Tiny)` aligned to a corner |
| Unavailable | `ColorFilter.grayscale(100)` |
| Loading | `Modifier.shimmer(enabled = painter == null)` on the real layout |

`Modifier.foreground(brush, shape, alpha)` exists precisely for the scrim case — it draws **after** the content, clipped to a shape.

**Sushi defines no media aspect ratios.** A port must define its own; see [food-commerce.md](food-commerce.md).

---

## 9. CTA placement `INFERRED`

Sushi ships no bottom action bar, but the ingredients tell you the intent:

| Placement | Implementation |
|---|---|
| Sticky bottom action | `SushiScaffold(bottomBar = { … })` with a Large Solid button, `spacing.base` padding |
| Inline action | Medium button, right-aligned in a `Row` |
| Row-trailing action | Small button or `SushiStepper` at the trailing edge |
| Dialog actions | full-width Text buttons stacked, hairline-separated |
| Bottom-sheet action | Large Solid button, `fillMaxWidth`, `spacing.base` padding |

The size ladder maps directly onto prominence: **Large = screen-level commitment, Medium = section-level, Small = row-level.** Only Large (48 dp) meets the touch-target guideline, which reinforces that reading.

---

## 10. Sticky and floating elements `SOURCE`

Sushi provides **`SushiScaffold`'s `topBar` and `bottomBar` slots and nothing else.** No collapsing toolbar, no sticky list headers, no FAB, no scroll-aware chrome.

The sample app does not even use `SushiScaffold` — it uses Material's `Scaffold` directly with a `SushiTheme` colour, and builds its own `AppTopBar` as a plain `Row`:

```kotlin
Row(modifier, verticalAlignment = CenterVertically,
    horizontalArrangement = Arrangement.spacedBy(spacing.extra)) {   // 16dp between actions
    SushiText(SushiTextProps(title, type = SushiTextType.Bold900), Modifier.weight(1f))
    SushiIcon(SushiIconProps(code = …, size = SushiIconSize.Size700))   // 22sp actions
    …
}
```

`INFERRED` — the app-bar convention that emerges: **title at `Bold900` (28 sp), taking `weight(1f)`; actions as 22 sp icons; 16 dp between actions; 12 dp page padding.** That is the only app-bar evidence in the repository.

---

## 11. Content and visual hierarchy `INFERRED`

Sushi expresses hierarchy through **three ramps**, applied in this order of preference:

```
1. COLOUR   text.primary → secondary → tertiary → quaternary → disabled
2. SIZE     050 (10sp) … 900 (28sp)
3. WEIGHT   Regular (400) default; SemiBold (600) for compact chrome
```

and through **two grounds**:

```
LIGHT   White surfaces + 1dp hairlines + recessed Grey050/Grey100 wells
DARK    Slate900 page → Slate800 surface → Slate700 nested
```

**Not** through elevation (two values: 0 and 3) and **not** through shadow (off entirely in dark mode).

Practical rules for a list row:

| Level | Style | Colour |
|---|---|---|
| Primary (name) | `Bold300`/`SemiBold300` 14 sp | `text.primary` |
| Secondary (cuisine, description) | `Regular200` 13 sp | `text.secondary` |
| Tertiary (price, time, metadata) | `Regular100` 12 sp | `text.tertiary` |
| Quaternary (disclaimers) | `Regular050` 10 sp | `text.quaternary` — **fails AA for body text**; metadata only |
| Emphasis (offer, rating) | `SemiBold` in a `SushiTag` | semantic hue |

---

## 12. Responsive behaviour `SOURCE`

**Sushi has none.** Verified absent: breakpoints, `WindowSizeClass` usage, adaptive navigation, orientation handling, max content width, responsive type scaling.

The one responsive value in the library is `SushiTooltipDefaults.maxWidth = LocalWindowInfo.current.containerDpSize.width * 0.8f`.

`INFERRED` — the blog's framing ("phones, tablets, desktops, foldables, TVs and smartwatches") describes an *ambition*; the implementation is phone-first with multiplatform *rendering*, not multiplatform *layout*. Do not assume otherwise from the marketing.

`RECOMMENDED` — a port must add:
1. A breakpoint token set (§3).
2. A max content width.
3. Responsive page margins (12 → 24 dp).
4. Adaptive column counts.
5. A rule for what a bottom sheet becomes on a wide screen (usually a side panel or a dialog).

---

## 13. Layout checklist for a port `RECOMMENDED`

**Port as-is:**
- 12 dp page margin (`pageSide`)
- gutter = page margin in grids
- `weight(1f)` on the text block in a row so trailing chrome stays anchored
- `contentPadding` (not outer padding) on horizontal rails
- hierarchy by colour ramp + size, not weight or shadow
- `SnapPosition.Start` for peeking carousels
- 12 dp between sections

**Add — Sushi has no answer:**
- breakpoints and a max content width
- a section-spacing scale (24 / 32)
- a list/list-item abstraction
- sticky headers and a collapsing app bar
- a bottom action bar
- an app bar and bottom navigation
- an empty-state layout
- safe-area handling beyond `ScaffoldDefaults.contentWindowInsets`

**Do not port:**
- the absence of a content-width cap on desktop and web
