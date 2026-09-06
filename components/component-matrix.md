# Component Matrix — Sushi Design System

> Machine-readable companion: [`../data/components.json`](../data/components.json)
> Detailed docs: [actions](actions.md) · [inputs](inputs.md) · [selection](selection-controls.md) · [content](content.md) · [feedback](feedback.md) · [overlays](overlays.md) · [structure](structure.md) · [media](media.md)
> Evidence: `SOURCE` unless noted.

**31 components** (18 atoms, 12 composed components, 1 text engine) + **16 modifiers/utilities**.

---

## Quick reference

| Component | Category | Variants | Sizes | States | Primary tokens | Flutter equivalent | Notes |
|---|---|---|---|---|---|---|---|
| **SushiText** | content | plain · markdown · prefix/suffix icon · continuous inline icon · underline · line-through · read-more · auto-size | 60 (`SushiTextType`) | default · truncated · expanded | `text.default`, `SushiTextType.Regular100`, gap `spacing.micro` | `Text.rich` + token `TextStyle` | Default is **12 sp**. Read-more affordance is unlabelled. |
| **SushiIcon** | content | static · clickable · bordered | 10 (`Size50`–`Size900`, **sp**) | default · pressed | `icon.primary`, `WasabiFontFamily` | `Icon` from a generated `IconData` catalogue | Font glyph → scales with text. **Renders nothing** on an unparsable code. No semantics. |
| **SushiButton** | action | Solid · Outline · Text · Underline | Small 25 · Medium 32 · Large 48 dp | default · pressed · disabled | `button.*`, `RoundedCornerShape(8)`, `regular200/300/400` | one widget + a type enum | **No loading state** — compose one via `content`. Min-target disabled. |
| **SushiTag** | content | Rounded · Capsule · RoundedOutline · CapsuleOutline · RoundedDashed · CapsuleDashed | Nano · Tiny · Small · Medium · Large · ExtraLarge | default · pressed | `theme.accentColor`, `tag.*`, `semiBold050–400`, r3/r30 | custom widget | 9 solid + 8 tint hues. Capsule × 1.5 horizontal padding. No role semantics. |
| **SushiCard** | structure | filled · outlined · elevated · dashed · ticket | — | default | `surface.primary`, r12, elevation **0** | `Container` + `BoxDecoration` | **Only component without a `Props` object.** |
| **SushiCheckBox** | selection | direction Start · End | Default 0.90 · Mini 0.75 (of 21 dp) | unchecked · checked · disabled | `base.theme.v600`, gap `macro` | `Semantics(checked:)` + custom box | **State not announced.** No indeterminate. Whole row is the target. |
| **SushiRadioButton** | selection | direction Start · End | 21 dp | unselected · selected · disabled | `base.theme.v500`, gap `macro`, `Regular300` | `Semantics(inMutuallyExclusiveGroup:)` | **Only control whose state IS announced.** No RadioGroup ships. |
| **SushiSwitch** | selection | direction Start · End | track 34 × thumb 20 dp | unchecked · checked · disabled · dragging | `base.theme.v500/v300`, `grey.v200/v500` | custom widget | Draggable. Announces role **Checkbox** (bug). State not announced. |
| **SushiTextField** | input | outlined (only) | content-driven | unfocused · focused · disabled · readOnly · error | `border.moderate/inverse/error`, r12, `regular300` | `TextField` + `InputDecoration` | Auto reset button. Two-tier prefix visibility. Focus = **`border.inverse`**, not brand. |
| **SushiOTPTextField** | input | Outlined · Filled · Underlined | cell 48 × 48, gap 8, length 6 | unfocused · focused · disabled · error | `text.*` for outline (not `border.*`), r8, 2 dp stroke | one hidden field + N painted cells | Generates `"OTP Digit N of M"` labels. |
| **SushiStepper** | action | zero/ADD · counting · at max · disabled | Small 72×26 · SmallV2 82×30 · Medium 90×32 · **Normal 120×40** · Large 104×48 | 4 (above) | `stepper.*`, border 0.7 dp, `SemiBold300–600`/`Bold600` | custom widget + `AnimatedSwitcher` | **The commerce control.** At count 0 the whole thing acts as ADD. No semantics. |
| **SushiDivider** | structure | Straight · StraightThick · Dashed · DashedMedium · Dotted · DottedSpaced · Vertical · VerticalDotted · ZigZag | thickness per type (0.8–8 dp) | default | `grey.v300` | `CustomPaint` | ZigZag's own KDoc says it should be project-specific. |
| **SushiImage** | media | plain · shaped · bordered · filtered · rotated | caller-driven | default | `ContentScale.Fit`, `Alignment.Center` | `ClipRRect` + `Image` | **No loading/error state** — the caller supplies the `Painter`. `ColorFilter.grayscale(pct)` helper. |
| **SushiAnimation** | media | 6 Lottie source types | caller-driven | playing · paused · scrubbed | `AutoPlay(iterations = 1)` | `lottie` package | `IterateForever = Int.MAX_VALUE`. |
| **SushiMedia** | media | `Image` · `Animation` | inherited | inherited | inherited | Dart `sealed class` + switch | Lets a **server** choose photo vs Lottie for one slot. |
| **SushiLoader** | feedback | one | min 50 dp | animating | `theme.v500`, 1000 ms linear | `CustomPaint` + controller | Two counter-rotating arcs (310° / 90°, inner = 0.71 × outer). **No determinate mode anywhere in Sushi.** |
| **SushiShimmer** | feedback | component · `Modifier.shimmer` · Overlay · Shape · Auto · manual progress | caller-driven | enabled · disabled · transitioning | `surface.shimmer`, `surface.primary`, 1000 ms + 50 ms | `ShaderMask` + `AnimatedOpacity` | **The canonical loading state.** Applied to the real layout, not a hand-built skeleton. |
| **SushiIndicator** | navigation | Balloon 1.5× · Shift 3× · Spring · Colored | dot 12–16 dp, gap 12 | active · inactive · transitioning | `DotGraphic`, `spacing.base` | `AnimatedBuilder` on `PageController` | **Scroll-linked**, not event-driven. Tap-to-page. |
| **SushiSnackbar** | feedback | message · message + action | content-driven | visible · dismissed | `surface.inverse`, `text.inverse`, `base.theme.v600`, r10 | custom overlay + controller | Short 1500 / Long 3500 / Indefinite. **Not announced to screen readers.** |
| **SushiTooltip** | overlay | with caret · caret-less · bordered | max width 80 % of container | hidden · shown | `surface.inverse`, r12, elevation 3, caret 16×8 | `OverlayEntry` + follower | `TooltipShape` emits container + caret as **one path**. |
| **SushiAlertDialog** | overlay | buttons Vertical · Horizontal | content-driven | shown · dismissed | `surface.primary`, r12, `Text` buttons, 0.5 dp dividers | `showDialog` | Buttons separated by hairlines, not spacing. |
| **SushiBottomSheet** | overlay | with · without drag handle | content-driven | hidden · partial · expanded | `surface.primary`, top r28, tonal 0 | `showModalBottomSheet` | Wraps M3 `ModalBottomSheet`; animation not overridden. |
| **SushiDropDown** | overlay | Text · CheckBox · RadioButton items | content-driven | collapsed · expanded | `surface.primary`, r4, shadow 3 | custom overlay / `showMenu` | **Bug:** `shadowElevation` reads `props.tonalElevation`. Single `DropDownEvent` stream. |
| **SushiHorizontalPager** | navigation | full-bleed · peeking | `PageSize` strategy | settled · dragging · settling | `SnapPosition.Start` | `PageView` + `PageController` | `SushiPagerScope` exposes per-page offset for parallax. |
| **SushiVerticalPager** | navigation | full-bleed · peeking | `PageSize` strategy | settled · dragging · settling | — | `PageView(vertical)` | Same scope contract. |
| **SushiViewFlipper** | content | FlipToTop · FlipToBottom | content-driven | playing · paused | 3000 ms dwell / 600 ms flip | `AnimatedSwitcher` + `Timer` | Auto-advances with **no pause affordance** (WCAG 2.2.2). |
| **SushiRatingBar** | content | interactive · display-only | star 20 dp, gap 10, count 5 | empty · partial · filled · pressed | vector drawables with a baked **`#F9CB2F`** | `Row` + `ShaderMask` | Does **not** use `colors.rating.*`. Per-star `contentDescription`. |
| **SushiScaffold** | structure | one | full screen | default | `surface.backgroundPrimary` | `Scaffold` | Sushi ships **no app bar, nav bar or FAB**. |
| **Calendar** *(undocumented)* | input | Horizontal · Vertical · Week · HeatMap · Year | `ContentHeightMode` | day positions (`MonthDate`/`InDate`/`OutDate`) | **none — fully unstyled** | use a Flutter package | API mirrors `kizitonwose/Calendar`; treat as vendored. **Do not port.** |
| **ToastController** | feedback | Short · Long | platform | shown | none — platform-rendered | `fluttertoast` / platform channel | Explicitly **not** part of Sushi's visual language. |
| **MarkdownParser** | utility | 9 processors | — | — | resolves `ColorName`+`ColorVariation` and `SushiFontWeight` | parser → `List<InlineSpan>` | Lets a **server** carry emphasis and semantic colour in one string. |

---

## Modifiers and utilities

| Symbol | Purpose |
|---|---|
| `Modifier.shimmer(...)` | Loading skeleton on any composable, with cross-fade |
| `Modifier.scaleOnPress(enabled, delayMs)` | 0.95 press scale, critically damped spring |
| `Modifier.atomClickable(...)` | Clickable with **opt-in** indication and **opt-in** 1000 ms debounce |
| `Modifier.sushiShadow(...)` | Shadow in light mode, **no-op in dark** |
| `Modifier.border(BorderSpec?)` | Solid/dashed, per-side, gradient-capable, shape-aware |
| `Modifier.dashedBorder(...)` | Simpler dashed rounded-rect (different units — see [borders.md §5](../foundations/borders.md)) |
| `Modifier.foreground(brush, shape, alpha)` | Gradient scrim over content |
| `Modifier.clip(percentage, ClipDirection)` | Partial reveal from Start/End/Top/Bottom |
| `Modifier.visibilityGone(enabled)` | Collapse to zero size (View `GONE`) |
| `Modifier.invisible()` / `invisibleIf(b)` | Keep space, skip drawing (View `INVISIBLE`) |
| `Modifier.ifTrue` / `ifNonNull` | Conditional modifier chaining |
| `Modifier.drawVerticalScrollbar` / `drawHorizontalScrollbar` | 4 dp overlay scrollbar, 250 ms fade |
| `rememberShakeController()` + `ShakeConfig` | Imperative shake for error/attention |
| `PassThroughBox` | `Box` that forwards constraints unchanged |
| `Modifier.contentDescription(String)` | **A test hook, not accessibility** — see [accessibility.md §4](../foundations/accessibility.md) |
| `noIndication()` | Draws nothing; installed globally by `SushiTheme` |

---

## Coverage by category

| Category | Ships | Does **not** ship |
|---|---|---|
| **Actions** | Button (4 variants × 3 sizes), Stepper, clickable Icon, clickable Tag | icon button, FAB, action group, link (use Underline button) |
| **Inputs** | TextField, OTP, Calendar *(undocumented)* | search bar, dropdown *select*, slider, date picker, autocomplete |
| **Selection** | CheckBox, RadioButton, Switch, DropDown items | segmented control, chip group, filter chip *component*, RadioGroup |
| **Navigation** | HorizontalPager, VerticalPager, Indicator | top app bar, bottom nav, tabs, breadcrumbs, nav rail |
| **Content** | Text, Icon, Tag, RatingBar, ViewFlipper | list, list item, avatar, badge, accordion, table |
| **Feedback** | Snackbar, Loader, Shimmer, Toast | banner, inline alert, determinate progress, empty state |
| **Overlays** | AlertDialog, BottomSheet, DropDown, Tooltip | popover, action sheet, full-screen modal |
| **Structure** | Card, Divider, Scaffold, PassThroughBox | section header, grid, spacer scale, list container |
| **Media** | Image, Animation, Media | video, avatar, thumbnail grid, image loading |

### Colour groups with no component `SOURCE`

Three semantic colour groups exist with **no matching composable**:

| Group | Roles | Values |
|---|---|---|
| `colors.slider` | 10 | all stubbed to `White` |
| `colors.filter` | 8 | all stubbed to `White` |
| `colors.aerobar` | 10 | **real values** (Charcoal900 / Green600 / Tangerine600 / Honey300 / Blue500 + tints) |

`INFERRED` — the colour layer was ported from Zomato's older View-based Sushi ahead of the Compose components. `aerobar` is the interesting one: it defines a complete five-state status vocabulary (`default`/`success`/`error`/`warning`/`discover`) with real colours, ready for a persistent order-status strip that does not exist here. See [../patterns/food-commerce.md](../patterns/food-commerce.md).

---

## Maturity

| Level | Components |
|---|---|
| **Stable, documented, previewed, showcased** | Text, Icon, Button, Image, CheckBox, RadioButton, Switch, Tag, TextField, Animation, Loader, Card, Indicator, Divider, Shimmer, Snackbar, BottomSheet, AlertDialog, DropDown, Media, OTP, HorizontalPager, VerticalPager, RatingBar, Tooltip, ViewFlipper |
| **Implemented, no dedicated doc page** | Stepper, Scaffold, MarkdownParser (documented under "Markdown"), Toast |
| **Undocumented / vendored** | Calendar (5 variants) — absent from the mkdocs nav, the blog and the sample app |
| **Colour only, no component** | Slider, Filter, Aerobar |

Screenshot tests (`screenshotTestXX/`) cover nine atoms: Animation, Button, Checkbox, Icon, Image, Loader, RadioButton, Switch, Text.

---

## Cross-component dependency graph `SOURCE`

```
SushiText ◀────────────┬─ SushiButton ──▶ SushiIcon
                       ├─ SushiTag ─────▶ SushiIcon
                       ├─ SushiCheckBox / SushiRadioButton / SushiSwitch
                       ├─ SushiTextField ──▶ SushiIcon (+ SushiDefaultIconSet.clearField)
                       ├─ SushiSnackbar
                       ├─ SushiStepper ────▶ SushiIcon (IconRemove / plus)
                       ├─ SushiTooltip ────▶ SushiImage
                       └─ SushiAlertDialog ▶ SushiButton, SushiImage

SushiMedia ──▶ SushiImage | SushiAnimation
SushiDropDown ──▶ SushiText | SushiCheckBox | SushiRadioButton
SushiIndicator ◀── pairs with ── SushiHorizontalPager / SushiVerticalPager
MarkdownParser ◀── SushiText, SushiButton (props.markdown == true)
```

**`SushiText` and `SushiIcon` are the two irreducible atoms.** Everything else composes them. Port those two first and correctly; everything downstream depends on their behaviour.
