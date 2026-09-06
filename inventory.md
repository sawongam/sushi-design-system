# Complete Inventory — Sushi Design System

> Every foundation, component, utility and asset found in the repository, with its source location, maturity and relationships.
> Evidence: `SOURCE` unless noted. Detailed treatment is linked from each row.

---

## A. Foundations

| # | Name | Source | Category | Purpose | Maturity | Related tokens | Notes |
|---|---|---|---|---|---|---|---|
| F1 | `SushiColorToken` | `sushi-core/.../core/SushiColorToken.kt` | colour | String-keyed external colour token | stable | — | The **entire** `sushi-core` module (39 lines). Pure Kotlin, no Compose — the seam for non-UI code. |
| F2 | `SushiRawColorTokens` | `foundation/SushiRawColorTokens.kt` | colour | 230 tokens: 224 literal ARGB (22 families × 10 steps + 4 absolutes) + 6 rating aliases | stable | — | KDoc: *"Direct usage of these colors is not recommended."* |
| F3 | Theme-aware palette | `foundation/Color.kt` | colour | 226 `ColorSpec` vals pairing a light and dark value, plus 4 plain | stable | F2 | Grey→Slate in dark; Corn/Avacado/Gold/Lemon invariant |
| F4 | `SushiColorScheme` | `foundation/SushiColorScheme.kt` (1052 ln) | colour | The shape: 15 semantic groups + 22 family groups + base + theme | stable | F2, F3 | **280** semantic roles |
| F5 | `sushiLightColorScheme` / `sushiDarkColorScheme` | `foundation/colorscheme/SushiColorScheme.kt` (784 ln) | colour | The two complete semantic maps | stable, **~40 stubbed roles** | F2, F4 | Dark is not derived from light |
| F6 | 20 brand variants | `foundation/colorscheme/Sushi*ColorScheme.kt` | colour | Avacado · Blue · Brown · Charcoal · Cider · Gold · Green · Grey · Honey · Indigo · Lime · Onion · Orange · Pink · Purple · **Red (default)** · Slate · Tangerine · Teal · Yellow | stable | F5 | Red's dark variant substitutes `Red600` for `v500` |
| F7 | `ColorSpec` hierarchy | `atoms/color/` (13 files) | colour | 8 implementations: Compose / Int / Hex / Provider / SchemeAdapted / ColorData / Gradient / Brush | stable | F2–F5 | `BrushSpec : ColorSpec` — **every** colour slot accepts a gradient |
| F8 | `SushiColorData` + `ColorName` + `ColorVariation` | `atoms/color/` | colour | Name+tint+alpha addressing, and token addressing | stable | F4, F7 | The server-driven colour path. 29 names × 10 tints. |
| F9 | `SushiTypographyTokens` | `foundation/SushiTypographyTokens.kt` | type | The 60 `TextStyle` primitives | stable | F11, F12 | All at `1.2.em` / `0.00.em` |
| F10 | `SushiTypography` + `sushiTypography()` | `foundation/SushiTypography.kt` | type | The theme bundle + its factory | stable | F9 | The data class needs 61 params; use the factory |
| F11 | `SushiFontWeight` | `foundation/SushiFontWeight.kt` | type | 6 weights, 300–800, with lowercase labels | stable | — | Labels are the wire contract |
| F12 | Text size scale | `foundation/Dimen.kt` | type | `SushiTextSize050`…`900` = 10,12,13,14,16,18,20,22,25,28 sp | stable | F9, F17 | Hand-tuned, not modular |
| F13 | `OkraFontFamily` / `WasabiFontFamily` | `foundation/Type.kt` + 5 actuals | type | Text and icon typefaces | stable | — | **Proprietary brand assets.** Weight binding is offset one step. |
| F14 | `TextTypeSpec` / `SushiTextType` | `atoms/text/SushiTextType.kt` | type | Deferred typography spec; 60-entry enum | stable | F9, F10 | `Regular50` vs `regular050` naming inconsistency |
| F15 | Spacing scale | `foundation/Dimen.kt` | space | 11 named steps `0,1,2,4,6,8,10,12,16,24,32` + 4 aliases | stable | — | No 4pt/8pt grid |
| F16 | `SushiDimension` | `foundation/SushiDimension.kt` | space | The theme bundle: `Spacing` + one `cornerRadius` | stable | F15 | The **entire** themeable dimension surface |
| F17 | `SushiIconSize` / `IconSizeSpec` | `atoms/icon/SushiIconSize.kt` | icon | 10 sizes in **sp**, mirroring the text ladder | stable | F12 | `Dp.asIconSizeSpec()` escape hatch |
| F18 | `SushiIconCodes` | `atoms/icon/SushiIconCodes.kt` (2374 ln) | icon | **1,179** codepoints, `U+E800`–`U+F4D4` | stable, **generated** | F13, F17 | `// Generated file. DO NOT EDIT.` |
| F19 | `SushiDefaultIconSet` | `atoms/icon/SushiDefaultIconSet.kt` | icon | Remappable semantic icon slots | stable, **1 slot** | F18 | Only `clearField`; the pattern should be extended |
| F20 | `SushiCornerRadius` | `foundation/Dimen.kt` | shape | 8 dp — the only shape token | stable, **rarely read** | F16 | No `Shapes` object exists |
| F21 | `SquircleShape` + `SquircleCornerSmoothing` | `shapes/squircle/` (5 files) | shape | Continuous-corner rounded rect, smoothing 0.55–1.0 | stable, **opt-in** | — | No shipped component uses it by default |
| F22 | `TicketShape` | `shapes/ticket/TicketShape.kt` | shape | Coupon notches | stable | — | The one commerce-specific shape. Takes **pixels**, not `Dp`. |
| F23 | `TooltipShape` | `shapes/tooltip/TooltipShape.kt` (780 ln) | shape | Container + caret as one `Path` | stable | — | Enables a continuous border around a tooltip |
| F24 | `CornerConfig` | `CornerConfig.kt` | shape | Nullable per-corner `Dp` with additive `+` operators | stable | F20 | Keeps nested surfaces concentric — worth porting |
| F25 | `BorderSpec` / `BorderType` / `BorderSides` | `atoms/border/` | border | Gradient, dashed, per-side, shape-aware borders | stable | F7 | Four capabilities Compose's `border` lacks |
| F26 | `spring()` | `animation/Spring.kt` | motion | Physically-parameterised spring, ζ ≈ 0.994 | stable | — | The only shared motion primitive |
| F27 | `noIndication()` | `foundation/Indication.kt` | motion | An `IndicationNodeFactory` that draws nothing | stable | — | Installed globally by `SushiTheme` |
| F28 | `SushiTheme` + 8 CompositionLocals | `foundation/Theme.kt` | theme | The single public read path | stable | all | Locals are `internal`; accessors are `@ReadOnlyComposable` |
| F29 | `SushiColorSchemeType` | `foundation/SushiColorSchemeType.kt` | theme | `Light` / `Dark` | stable | F3 | Adding a third value would break `ColorSchemeTypeAdaptedColorSpec` |
| F30 | `ThemedProps` / `ThemedPropsProvider` | `foundation/ThemedProps.kt` | theme | Per-scheme prop variants | stable, **used only by gradients** | F29 | |
| F31 | `Modifier.contentDescription` | `accessibility/AccessibilityModifier.kt` | a11y | A **custom** `SemanticsPropertyKey` | stable | — | **Not real accessibility** — a test hook. See `foundations/accessibility.md §4`. |

---

## B. Components

### Atoms (18)

| # | Name | Source | Purpose | Maturity | Related components |
|---|---|---|---|---|---|
| C1 | `SushiText` | `atoms/text/` (782 ln) | All text; markdown, inline icons, decorations, read-more | stable · doc · preview · screenshot-test | Icon, MarkdownParser |
| C2 | `SushiIcon` | `atoms/icon/` | Icon-font glyph as scalable text | stable · doc · preview · screenshot-test | Text |
| C3 | `SushiButton` | `atoms/button/` (11 files) | 4 types × 3 sizes | stable · doc · preview · screenshot-test | Text, Icon, Loader |
| C4 | `SushiTag` | `atoms/tag/` | 6 types × 6 sizes | stable · doc · preview | Text, Icon |
| C5 | `SushiCard` | `atoms/card/` | Contained surface | stable · doc · preview | Divider, Border |
| C6 | `SushiCheckBox` | `atoms/checkbox/` | Boolean selection, 2 sizes | stable · doc · preview · screenshot-test | Text, DropDown |
| C7 | `SushiRadioButton` | `atoms/radio/` | Exclusive selection | stable · doc · preview · screenshot-test | Text, DropDown |
| C8 | `SushiSwitch` | `atoms/switch/` | Draggable toggle (34 × 20 dp) | stable · doc · preview · screenshot-test | Text |
| C9 | `SushiTextField` | `atoms/textfield/` | Outlined text input, 42 colour slots | stable · doc · preview | Icon, Text, DefaultIconSet |
| C10 | `SushiDivider` | `atoms/separator/` | 9 line styles | stable · doc · preview | — |
| C11 | `SushiImage` | `atoms/image/` | Painter-backed image + filters | stable · doc · preview · screenshot-test | Media, Border |
| C12 | `SushiAnimation` | `atoms/animation/` (+5 actuals) | Lottie, 6 source types | stable · doc · preview · screenshot-test | Media |
| C13 | `SushiLoader` | `atoms/loader/` | Two counter-rotating arcs | stable · doc · preview · screenshot-test | Button |
| C14 | `SushiShimmer` + `Modifier.shimmer` | `atoms/shimmer/` + `modifiers/shimmer/` | Skeleton loading on the **real** layout | stable · doc · preview | all |
| C15 | `SushiIndicator` | `atoms/indicators/` (7 files) | 4 page-indicator styles | stable · doc · preview | Pagers |
| C16 | `SushiSnackbar` + host | `atoms/snackbar/` | Transient message, generic host state | stable · doc · preview | Text, Scaffold |
| C17 | `SushiComponentBase` | `atoms/internal/` | Every atom's root → `PassThroughBox` | internal | — |
| C18 | `ContinuousIconProps` | `atoms/text/` | Inline-flow icon spec for `SushiText` | stable | Text, Icon |

### Composed components (12)

| # | Name | Source | Purpose | Maturity | Related |
|---|---|---|---|---|---|
| C19 | `SushiBottomSheet` | `components/bottomsheet/` | Modal sheet, top r28 | stable · doc · preview | Scaffold |
| C20 | `SushiAlertDialog` | `components/dialogs/` | Modal decision, 2 button layouts | stable · doc · preview | Button, Image, Text |
| C21 | `SushiDropDown` | `components/dropdown/` | Anchored menu: text / checkbox / radio items | stable · doc · preview · **1 bug** | Text, CheckBox, Radio |
| C22 | `SushiTooltip` | `components/tooltip/` (4 files) | Anchored hint with caret | stable · doc · preview | Text, Image, TooltipShape |
| C23 | `SushiMedia` | `components/media/` | Image-or-animation sealed dispatch | stable · doc · preview | Image, Animation |
| C24 | `SushiOTPTextField` | `components/otptextfield/` (5 files) | 3 cell styles, 48 × 48 | stable · doc · preview | TextField |
| C25 | `SushiHorizontalPager` | `components/pager/` | Horizontal pages + `SushiPagerScope` | stable · doc · preview | Indicator |
| C26 | `SushiVerticalPager` | `components/pager/` | Vertical pages | stable · doc · preview | Indicator |
| C27 | `SushiRatingBar` | `components/ratingbar/` | 5 stars, fractional fill | stable · doc · preview | — |
| C28 | `SushiViewFlipper` | `components/viewflipper/` | Auto-cycling content | stable · doc · preview | — |
| C29 | `SushiStepper` | `components/stepper/` (5 files) | **The commerce control** — ADD → counter | stable · **no doc page** | Button, Icon |
| C30 | `SushiScaffold` | `components/scaffold/` | Screen skeleton | stable · **no doc page** | all |

### Other (2)

| # | Name | Source | Purpose | Maturity |
|---|---|---|---|---|
| C31 | `MarkdownParser` + 9 processors | `markdown/` (14 files) | Inline styled-text engine | stable · partially documented (5 of 9 processors) |
| C32 | `ToastController` | `toast/` (+5 actuals) | Platform-native toast | stable · **no doc page** · not part of the visual language |

### Undocumented / vendored

| # | Name | Source | Status |
|---|---|---|---|
| C33 | `HorizontalCalendar` · `VerticalCalendar` · `WeekCalendar` · `HeatMapCalendar` · `YearCalendar` | `components/calender/` (**30+ files**) | **Undocumented.** Absent from the mkdocs nav, the blog and the sample app. Fully unstyled (slot-driven). API mirrors `kizitonwose/Calendar` — treat as vendored. |

---

## C. Modifiers and utilities (16)

| Symbol | Source | Purpose |
|---|---|---|
| `Modifier.shimmer(...)` | `modifiers/shimmer/Shimmer.kt` | Loading skeleton with cross-fade |
| `Modifier.scaleOnPress(...)` | `modifiers/scaleonpress/` (2 files) | 0.95 press scale, critically damped |
| `Modifier.atomClickable(...)` | `modifiers/ModifierUtils.kt` | Clickable with opt-in indication and opt-in 1000 ms debounce |
| `Modifier.sushiShadow(...)` | `modifiers/ModifierUtils.kt` | Shadow in light, **no-op in dark** |
| `Modifier.border(BorderSpec?)` | `atoms/border/BorderSpec.kt` | Gradient / dashed / per-side / shape-aware |
| `Modifier.dashedBorder(...)` | `modifiers/ModifierUtils.kt` | Simpler dashed rounded rect (different units) |
| `Modifier.foreground(...)` | `modifiers/foreground/` | Gradient scrim over content |
| `Modifier.clip(pct, direction)` | `modifiers/clip/Clip.kt` | Partial reveal from any edge |
| `Modifier.visibilityGone(...)` | `modifiers/visibility/` | View `GONE` semantics |
| `Modifier.invisible()` / `invisibleIf()` | `modifiers/ModifierUtils.kt` | View `INVISIBLE` semantics |
| `Modifier.ifTrue` / `ifNonNull` | `modifiers/ModifierUtils.kt` | Conditional chaining |
| `Modifier.drawVerticalScrollbar` / `Horizontal` | `modifiers/scrollbar/ScrollBar.kt` | 4 dp bar, 250 ms fade |
| `rememberShakeController()` + `ShakeConfig` | `modifiers/shake/` | Imperative shake — **wired into nothing** |
| `PassThroughBox` | `layout/PassThroughBox.kt` | Forwards constraints unchanged |
| `HorizontalDragGestureDetector` / `TapGestureDetector` | `gestures/` | Low-level gesture helpers |
| `DebouncedEventHandler` | `modifiers/ModifierUtils.kt` | 1000 ms default debounce |

Plus: `SushiPreview` / `@SushiPreview` (`internal/`), `ColorUtils`, `UnitConvertors` (`toPx`/`toSp`), `takeIfSpecified` (`utils/`), `ExperimentalSushiApi` and `RawRes` (`foundation/`).

---

## D. Colour groups with no component

| Group | Roles | Values | Status |
|---|---|---|---|
| `colors.slider` | 10 | all stubbed to `White` | roadmap |
| `colors.filter` | 8 | all stubbed to `White` | roadmap |
| `colors.aerobar` | 10 | **real values** | a persistent 5-state status strip that was never built in Compose |
| `colors.crystal` | 4 | real values | live order-tracking map |
| `colors.res` | 13 | real values | restaurant-rating badge ramp |
| `colors.dish` | 3 | real values | dish-rating chip |

`INFERRED` — the colour layer was ported from Zomato's older View-based Sushi ahead of the Compose components.

---

## E. Assets

| Asset | Location | Note |
|---|---|---|
| Okra `.ttf` × 8 | `commonMain/composeResources/font/`, `androidMain/res/font/` | `okra_extrabold.ttf` ships but is **never referenced** |
| `wasabicons.ttf` | 3 locations, kept in sync by CI | Icon font |
| `sushi_rating_star.xml` / `_outline.xml` | `commonMain/composeResources/drawable/` | The **only** vector drawables. Fill `#F9CB2F` is hard-coded and is not a Sushi token. |
| `collection_lottie.json` | `commonMain/composeResources/files/` | A sample Lottie |
| 26 `preview_*.png` | `docs/` | Hand-captured documentation screenshots |

---

## F. Tooling

| Tool | Location | Purpose | Maturity |
|---|---|---|---|
| `wasabi` CLI | `dev-tools/wasabi/` | Fontello config → `SushiIconCodes.kt` + `icon-browser.md` | **mature, CI-automated** |
| Publishing convention plugin | `build-logic/publishing/` | Maven publishing for both modules | stable |
| MkDocs site | `mkdocs-website/` → `docs/` | 39 pages, GitHub Pages | stable, **has drifted from source** |
| Sample app | `app/` | 27 showcase screens, 20 theme variants, light/dark | **the best design reference in the repo** |
| Website | `website/` | Compose-for-WASM component browser | stable |
| Screenshot tests | `sushi-compose/src/screenshotTestXX/` | 9 atoms | **partial coverage (9 of 31)** |
| CI workflows | `.github/workflows/` | wasabi · version-bump · publish-release · sample-app-release | stable |

---

## G. Counts

| Thing | Count |
|---|---|
| Foundation areas documented | 11 |
| Colour families | 22 |
| Colour steps per family | 10 |
| Raw colour tokens | **230** — 224 literal `Color(0x…)` vals + 6 rating aliases |
| Theme-aware `ColorSpec` vals | **226** adapted pairs + 4 plain (`Black`, `PureBlack`, `White`, `Transparent`) |
| Semantic colour groups | 15 |
| Semantic colour roles | **280** (274 in the 14 overridden groups + 6 in `RatingColorScheme`) |
| Brand variants | 20 |
| Typography tokens | 60 (6 weights × 10 sizes) |
| Spacing steps | 11 + 4 aliases |
| Icon codepoints | 1,179 |
| Observed corner radii | 9 distinct values |
| Elevation values | **2** (0 and 3 dp) |
| Components | 31 (+5 undocumented calendar variants) |
| Modifiers and utilities | 16 |
| Platform-forked concerns | 8 |
| Kotlin files in `sushi-compose` | ~300 |
| Kotlin files in `sushi-core` | **1** |
