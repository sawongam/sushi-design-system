# Shapes and Radii — Sushi Design System

> Machine-readable companion: [`../data/shapes.json`](../data/shapes.json)
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. There is no shape scale `SOURCE`

Sushi ships **no `Shapes` object**. There is no `SushiShapes` type, no small/medium/large shape ladder, and no `shapes` parameter on `SushiTheme`. The theme forwards Material's shapes through untouched:

```kotlin
MaterialTheme(colorScheme = …, shapes = MaterialTheme.shapes, typography = …)
```

The one shape token that exists is:

```kotlin
val SushiCornerRadius = 8.dp                       // foundation/Dimen.kt
SushiTheme.dimens.cornerRadius                     // == 8.dp by default
```

…and **almost no shipped component reads it.** Components either hard-code a radius in their `*Defaults` object or derive one from a *spacing* token (`spacing.base` = 12, `spacing.macro` = 8, `spacing.large` = 10, `spacing.mini` = 6).

`INFERRED` — `SushiTheme.dimens.cornerRadius` is a hook for **consumer app code**, not the source of Sushi's own radii. Do not assume changing it re-skins the library.

> `DOCUMENTED` discrepancy: `mkdocs-website/docs/foundations/theme.md` shows `SushiTheme(colorScheme = …, typography = …, shapes = CustomShapes)`. **`SushiTheme` has no `shapes` parameter.** Prefer the implementation.

---

## 2. The de-facto radius scale `SOURCE`

Aggregated from every component default:

| dp | Where |
|---|---|
| **3** | `SushiTag` — Rounded / RoundedOutline / RoundedDashed, all sizes except Nano |
| **4** | `SushiTag` — Rounded at size Nano |
| **4** | `SushiDropDown` container |
| **6** | `SushiStepper` at size Small (`spacing.mini`) |
| **8** | `SushiButton` — all types, all sizes |
| **8** | `SushiOTPTextField` cell |
| **8** | `SushiStepper` — all sizes except Small (`spacing.macro`) |
| **10** | `SushiSnackbar` container (`spacing.large`) |
| **12** | `SushiCard` default (`spacing.base`) |
| **12** | `SushiTextField` container |
| **12** | `SushiTooltip` container |
| **12** | `SushiAlertDialog` container (`spacing.base`) |
| **20** | `SushiShimmerType.Shape` default |
| **28** | `SushiBottomSheet` — **top corners only** |
| **30** | `SushiTag` — Capsule / CapsuleOutline / CapsuleDashed |

`INFERRED` — two clusters with a clear meaning:

- **3–6 dp: inline chrome.** Tags, dropdown, small stepper. These sit *inside* other surfaces and must not compete with them. A tag at 12 dp radius on a 12 dp card would read as a nested card.
- **8–12 dp: surfaces.** Anything the user perceives as a distinct plane — button, card, field, tooltip, dialog.
- **28 dp: screen-edge overlays.** The bottom sheet meets the device edge, so it needs a radius large enough to read against a full-bleed background.
- **30 dp: pills.**

The nesting logic is real: a 3 dp tag inside an 8 dp button inside a 12 dp card produces a coherent depth reading.

---

## 3. Pills and circles `SOURCE`

Sushi's "capsule" is **`RoundedCornerShape(30.dp)`, not `CornerSize(50%)`**.

Consequence: a capsule is only a true pill while the element is ≤ 60 dp tall. Above that it degrades to a heavily rounded rectangle. Since tags top out at ExtraLarge (roughly 16 sp text + 24 dp padding ≈ 45 dp), it always looks right *in practice* — but a port that reuses the capsule shape on a taller element will get a different result. Prefer `StadiumBorder`/`BorderRadius.circular(height/2)` in a port and note the divergence.

True circles use `CircleShape`: indicator dots (`DotGraphic.shape` default) and the switch thumb.

---

## 4. Custom shapes `SOURCE`

Sushi ships three real shape primitives. All three are in `com.zomato.sushi.compose.shapes`.

### 4.1 `SquircleShape` — continuous-curvature rounded rectangle

iOS-style corner smoothing built from cubic Bezier segments rather than circular arcs.

```kotlin
SquircleShape(radius = 12.dp, cornerSmoothing = SquircleCornerSmoothing.Medium)
SquircleShape(percent = 100)                                  // fully rounded squircle
SquircleShape(topStart = 12.dp, topEnd = 12.dp, bottomStart = 0.dp, bottomEnd = 0.dp)
```

Factories accept `Int` percent, `Dp`, raw `Float` pixels, or `CornerSize`, uniformly or per-corner.

`SquircleCornerSmoothing`:

| Level | Value | Meaning |
|---|---|---|
| `None` | 0.55 | degenerates to a plain `RoundedCornerShape` |
| `Small` | 0.67 | slightly pronounced |
| `Medium` (**default**) | 0.72 | quite pronounced |
| `High` | 0.80 | highly pronounced |
| `Full` | 1.00 | fully pronounced squircle |

0.55 is approximately the circular-arc Bezier constant, which is why it collapses to a normal rounded rect.

**Usage in the library:** `SushiStepper` previews and app code. It is **not the default for any shipped component** — it is an opt-in expressive shape.

### 4.2 `TicketShape` — the coupon shape

```kotlin
TicketShape(circleRadius: Float /* pixels */, offsetPercentFromTop: Float /* 0..1 */)
```

A rectangle with a **semi-circular notch cut from the left and right edges** at the same height. Used for vouchers, coupons and boarding-pass-style cards.

This is the **only shape in Sushi that exists purely for a commerce concept**, which makes it disproportionately relevant to a food-delivery port. See [../patterns/food-commerce.md](../patterns/food-commerce.md).

Note the API takes **pixels**, not `Dp` — callers use `24.dp.toPx()`. The `Dp`↔px conversion is the caller's problem, which is an API wart worth fixing in a port.

### 4.3 `TooltipShape` — container plus caret as one path

```kotlin
TooltipShape(
    topStart, topEnd, bottomEnd, bottomStart: CornerSize,
    pointerWidth = 24.dp, pointerHeight = 12.dp,
    pointerPosition = TooltipPointerPosition.Bottom,   // Top | Bottom | Left | Right
    pointerBias = 0.5f                                 // 0 = start, 0.5 = centre, 1 = end
)
```

The container and the triangular pointer are emitted as a **single `Path`**. That is what makes a *continuous border around a tooltip including its caret* possible — with a separate caret you get a seam. If your port needs bordered tooltips, replicate this.

Corner clamping: if `topStart + bottomStart` (or the end pair) exceeds the minimum dimension, both are scaled down proportionally rather than throwing.

There is a **second, separate caret mechanism**: `SushiTooltipDefaults.caretShape()` → `DefaultTooltipCaretShape(16 × 8 dp)`, used by the Material-3-based `BaseSushiTooltip` path. `SushiTooltipDefaults.noCaretShape` renders an empty rect to hide it. The two mechanisms have different default sizes (16 × 8 vs 24 × 12); do not conflate them.

---

## 5. `CornerConfig` — composable per-corner radii `SOURCE`

```kotlin
data class CornerConfig(topStart: Dp?, topEnd: Dp?, bottomEnd: Dp?, bottomStart: Dp?)

operator fun CornerConfig?.plus(other: CornerConfig): CornerConfig   // per-corner sum
operator fun CornerConfig?.plus(other: Dp): CornerConfig             // uniform inflation
fun CornerConfig.toShape(defaultRadius: Dp = 0.dp): RoundedCornerShape
```

Null corners fall back to `defaultRadius` in `toShape`.

The `+ Dp` operator is the interesting one. It is how Sushi keeps **nested rounded surfaces concentric**: the outer container's radius should equal the inner radius *plus* the padding between them, otherwise the corners look pinched.

```
outerRadius = innerCornerConfig + padding
```

`RECOMMENDED` — port this helper, not just the values. It is a small piece of code that prevents a whole category of visual bug.

---

## 6. Clipping rules `SOURCE`

| Rule | Detail |
|---|---|
| Buttons clip before click | `SushiSurfaceButtonImpl` applies `Modifier.clip(shape)` **before** `.clickable`, so the ripple is bounded by the button shape. |
| Text buttons do not clip | `SushiTextButton` has no clip and passes `indication = null` — no ripple, no clipped surface. |
| Cards delegate | `SushiCard` passes `shape` to Material 3 `Card`; the border is drawn *outside* by `Modifier.border(BorderSpec)`. |
| **Border shape must match the surface shape** | `BorderSpec` carries its own `shape`. For non-rectangular shapes (Ticket, Squircle) the caller must pass the **same shape** to both the surface and the `BorderSpec`, or the outline and the fill diverge. The `SushiCard` ticket preview does exactly this. |
| Partial clipping | `Modifier.clip(percentage: Float, direction: ClipDirection)` with `Start` / `End` / `Top` / `Bottom` — for partial-reveal and progress-fill effects. |

---

## 7. Asymmetric shapes `SOURCE`

Only two asymmetric shapes exist:

1. **`SushiBottomSheet`** — `RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp)`; bottom corners square because the sheet meets the screen edge.
2. **`TicketShape`** — asymmetric on the vertical axis via `offsetPercentFromTop`.

`SquircleShape` and `CornerConfig` both *support* per-corner radii, but no shipped component uses them asymmetrically.

---

## 8. Porting notes `RECOMMENDED`

| Sushi | Flutter |
|---|---|
| `RoundedCornerShape(8.dp)` | `BorderRadius.circular(8)` / `RoundedRectangleBorder` |
| Per-corner `RoundedCornerShape(topStart = …)` | **`BorderRadiusDirectional.only(topStart: …)`** — Compose's start/end is RTL-aware; `BorderRadius.only` uses left/right and will break RTL |
| `RoundedCornerShape(30.dp)` (capsule) | `StadiumBorder` — and note the behaviour change described in §3 |
| `CircleShape` | `BoxShape.circle` / `CircleBorder` |
| `SquircleShape` | **No built-in equivalent.** Flutter's `ContinuousRectangleBorder` uses a *different* curvature function and does not match `SquircleCornerSmoothing`. Either implement a custom `ShapeBorder` with the same Bezier smoothing factor, or accept `BorderRadius` and document the divergence. Do not silently substitute. |
| `TicketShape` | Custom `ShapeBorder`: `Path.combine(PathOperation.difference, rect, circles)`, or an even-odd path |
| `TooltipShape` | Custom `ShapeBorder` emitting container + pointer as one `Path`, so a border stroke stays continuous |
| `CornerConfig` | A small value class with `+` operators; genuinely worth porting |
| `Modifier.clip(percentage, direction)` | `ClipRect` with a computed `Rect`, or `Align` + `FractionallySizedBox` |

**A port should also add what Sushi lacks:** a named shape scale. Recommended, derived from the observed clusters:

```
shapeInline  =  4   // tags, chips, small chrome
shapeControl =  8   // buttons, inputs, steppers
shapeSurface = 12   // cards, sheets, dialogs, tooltips
shapeOverlay = 28   // bottom sheets
shapePill    = stadium
```

See [../flutter/recommended-flutter-architecture.md](../flutter/recommended-flutter-architecture.md).
