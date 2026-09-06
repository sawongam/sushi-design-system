# Dimensions — Sushi Design System

> Machine-readable companion: [`../data/dimensions.json`](../data/dimensions.json)
> Related: [spacing.md](spacing.md) for the spacing ramp.
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. What the theme actually exposes `SOURCE`

```kotlin
data class SushiDimension(
    val spacing: Spacing = Spacing(),
    val cornerRadius: Dp = SushiCornerRadius   // 8.dp
)
```

That is the **entire** themeable dimension surface: a spacing ramp and one corner radius. Every other size in Sushi lives in a per-component `*Defaults` object and is not themeable.

`INFERRED` — this is an explicit architectural boundary. Sushi's position: *spacing and radius are design tokens; component geometry is component behaviour.* It keeps the theme small and the components predictable, at the cost of making density changes (e.g. a "compact mode") impossible without forking components.

Source: `foundation/SushiDimension.kt`, `foundation/Dimen.kt`

---

## 2. Control heights `SOURCE`

### Buttons — `SushiButtonDefaults.getButtonMinHeight()`

| Size | Min height |
|---|---|
| Small | **25 dp** |
| Medium | **32 dp** |
| Large | **48 dp** |

These are *minimums*. The button is wrapped in `width(IntrinsicSize.Max).height(IntrinsicSize.Max)`, so it hugs its content and grows past the minimum when the content demands it.

### Stepper — `StepperDefaults.stepperDimensions`

The only component in Sushi with a **fixed width and height**:

| Size | Width | Height |
|---|---|---|
| Small | 72 | 26 |
| SmallV2 | 82 | 30 |
| Medium | 90 | 32 |
| **Normal** (default) | **120** | **40** |
| Large | 104 | 48 |

Fallback (unknown size): 120 × 40.

Note the sizes do **not** order monotonically: `Normal` is *wider* than `Large` (120 vs 104) while `Large` is *taller* (48 vs 40). `INFERRED` — `Large` is the touch-optimised variant (48 dp tall) and `Normal` is the label-optimised one (wide enough for "ADD" plus a two-digit count at 19 dp type). The names describe intent, not magnitude.

### Selection controls

| Control | Declared | Actually drawn |
|---|---|---|
| `SushiCheckBox` | `checkBoxSize = 21.dp` | `21 × scale`, where scale = **0.90** (Default) or **0.75** (Mini) → **18.9 dp** / **15.75 dp** |
| `SushiRadioButton` | `radioButtonSize = 21.dp` | 21 dp |
| `SushiSwitch` | `switchSize = 21.dp` | **unused** — the real geometry comes from `SwitchImpl` |

`SushiSwitch` real geometry (`SwitchImpl`):

| Constant | Value |
|---|---|
| `TrackWidth` | 34 dp |
| `TrackStrokeWidth` | 14 dp |
| `ThumbDiameter` | 20 dp |
| `ThumbPathLength` | 14 dp (= 34 − 20) |
| `DefaultSwitchPadding` | 2 dp |
| `ThumbRippleRadius` | 24 dp |
| `SwitchPositionalThreshold` | 0.7 |
| `SwitchVelocityThreshold` | 125 dp |

So the switch is **34 × 20 dp**, not 21 dp. Treat `SushiSwitchDefaults.switchSize` as vestigial.

### Other

| Component | Size |
|---|---|
| OTP cell | 48 × 48 dp, 8 dp gap, default length 6 |
| Rating star | 20 dp tall (asset intrinsic 20 × 19.13), 10 dp gap, 5 stars |
| Loader | min 50 dp; stroke = `min(w,h)/13`; inner arc radius = **0.71 ×** outer |
| Tooltip caret | 16 × 8 dp |
| `TooltipShape` pointer (separate mechanism) | 24 × 12 dp |
| Scrollbar | 4 dp thick, 250 ms fade |

---

## 3. Icon sizes `SOURCE`

Icons are **font glyphs**, so their sizes are in **sp**, not dp, and they scale with the user's text-size preference.

| Token | sp |
|---|---|
| `Size50` | 10 |
| `Size100` (**default**) | 12 |
| `Size200` | 13 |
| `Size300` | 14 |
| `Size400` | 16 |
| `Size500` | 18 |
| `Size600` | 20 |
| `Size700` | 22 |
| `Size800` | 25 |
| `Size900` | 28 |

This ladder is **identical to the text-size ladder**. That is the whole point: an icon at `Size300` sits on the same optical line as text at `Regular300`. `Dp.asIconSizeSpec()` converts a Dp to sp at composition time as an escape hatch.

### Contextual icon defaults

| Context | Icon size |
|---|---|
| Button Small / Medium / Large | 13 / 14 / **18** sp |
| Button with explicit `fontType` | follows that style's `fontSize` instead |
| Tag Nano→ExtraLarge | 10 / 12 / 13 / 14 / 16 / 16 sp |
| Stepper Small, SmallV2, Medium | `Size100` (12 sp) |
| Stepper Normal | `Size300` (14 sp) |
| Stepper Large | `Size500` (18 sp) |

Note the **Large button's icon (18 sp) is larger than its label (16 sp)** — icons need slightly more optical weight than type at the same nominal size. Tags do not do this (16/16 at Large), which is a small inconsistency.

See [iconography.md](iconography.md).

---

## 4. Divider thickness `SOURCE`

| Type | Thickness |
|---|---|
| `Straight`, `Dashed`, `DashedMedium` | 1 dp |
| `StraightThick` | **8 dp** |
| `Dotted`, `VerticalDotted` | 3 dp |
| `DottedSpaced` | 0.8 dp |
| `Vertical` | 1 dp |
| `ZigZag` | `type.height ?: 24 dp` |

For the dotted variants the "thickness" is the **stroke width of a round-capped dashed line**, so it reads as dot diameter rather than line weight.

---

## 5. Widths and maximums `SOURCE`

| Constraint | Value |
|---|---|
| Tooltip max width | **80 % of the container width** (`LocalWindowInfo.current.containerDpSize.width * 0.8f`) |
| Shimmer highlight band | 500 px (float, not dp) |
| Screen content width | **unconstrained** — Sushi defines no max content width |

`INFERRED` — the absence of a max content width is significant. Sushi is a **phone-first** system. Despite being Compose Multiplatform (desktop, web, tablet), it ships no breakpoints, no adaptive layout helpers and no width caps. See [../patterns/layout.md](../patterns/layout.md) §Responsive.

---

## 6. Elevation values `SOURCE`

| Context | dp |
|---|---|
| `SushiCard` default | **0** |
| Tooltip container | 3 |
| Dropdown shadow | 3 |
| Dropdown tonal | 0 |
| Bottom sheet tonal | 0 |
| Switch thumb (Material inherited) | 1 resting / 6 pressed |

That is the complete elevation vocabulary: **0 and 3**. See [elevation.md](elevation.md).

---

## 7. Touch targets — the important finding `SOURCE`

Sushi **actively disables** Material's minimum interactive size:

```kotlin
CompositionLocalProvider(LocalMinimumInteractiveComponentSize provides 0.dp) { … }
```

This appears in `ButtonImpl` and in `SushiCheckBox`.

Consequently **nothing in Sushi guarantees a 48 dp target**:

| Element | Effective size |
|---|---|
| Button Small | 25 dp tall |
| Button Medium | 32 dp tall |
| Stepper Small | 26 dp tall |
| Checkbox Mini | ~15.75 dp drawn |
| Checkbox Default | ~18.9 dp drawn |
| Switch | 34 × 20 dp |
| Icon at `Size100` with `onClick` | 12 sp — roughly 12 dp |

`INFERRED` — the rationale is density. Sushi renders restaurant lists, dish rows and filter strips where a 48 dp floor on every chip and stepper would destroy the layout. Sushi pushes the responsibility for hit-area expansion onto the caller.

`RECOMMENDED` — **a Flutter port must re-introduce this explicitly.** Either wrap interactive primitives so the *gesture* area is at least 48 dp even when the *visual* is smaller (Flutter: a `SizedBox`/`Center` around the visual inside the `GestureDetector`, or `MaterialTapTargetSize.padded`), or document per component that the caller must do it. Silently inheriting Sushi's behaviour ships an accessibility regression. See [accessibility.md](accessibility.md).

---

## 8. Media sizing `SOURCE`

`SushiImageProps` exposes `width`, `height`, `aspectRatio` and `scaleFactor`; `SushiAnimationProps` exposes the same set.

Defaults: `contentScale = ContentScale.Fit`, `alignment = Alignment.Center`, `alpha = 1.0`, `colorFilter = null`.

**Sushi defines no standard media sizes** — no avatar sizes, no thumbnail sizes, no hero-image aspect ratios. Media sizing is entirely a product decision. A food app will need to define its own (see [../patterns/food-commerce.md](../patterns/food-commerce.md)).

---

## 9. Porting checklist `RECOMMENDED`

1. Port the **per-size lookup tables** (button heights, stepper dimensions, tag padding, icon sizes) as `const` maps, mirroring Sushi's `*Defaults` objects.
2. Keep **icon sizes in text units** so they inherit text scaling — in Flutter, multiply by `MediaQuery.textScalerOf(context)`.
3. Treat `SushiSwitchDefaults.switchSize` and the `button.tertiary*` colours as dead code; do not port them.
4. **Add** a touch-target guarantee (§7).
5. **Add** a max content width and breakpoints (§5) — Sushi has none and a Flutter app will run on tablets and web.
6. Normalise the 0.5/0.7 dp hairlines to a device-pixel-aware hairline.
