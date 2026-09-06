# Actions — SushiButton, SushiStepper

> [← Component matrix](component-matrix.md) · Machine-readable: [`../data/components.json`](../data/components.json)
> Evidence: `SOURCE` unless noted.

---

# SushiButton

## Overview

| | |
|---|---|
| **Name** | `SushiButton` |
| **Category** | Action |
| **Layer** | Atom |
| **Purpose** | The system's only button. Every tap-to-act affordance. |
| **Source** | `atoms/button/` — `SushiButton.kt`, `SushiButtonProps.kt`, `SushiButtonDefaults.kt`, `SushiButtonType.kt`, `SushiButtonSize.kt`, `SushiSolidButton.kt`, `SushiOutlineButton.kt`, `SushiTextButton.kt`, `SushiSurfaceButtonImpl.kt`, `ButtonImpl.kt`, `SushiButtonContentImpl.kt` |
| **Typical use** | Primary CTA ("Add to cart", "Place order"), secondary actions, inline text links, dialog actions |
| **Anti-use** | Quantity changes (use `SushiStepper`) · navigation between peers (use a pager or your nav layer) · toggling a setting (use `SushiSwitch`) · a tappable label with no action semantics (use `SushiTag`) |
| **Related** | `SushiIcon` (prefix/suffix), `SushiText` (label), `SushiStepper`, `SushiAlertDialog` |

## Anatomy

```
┌──────────────────────────────────────────────┐
│  container  (surface · shape · border)       │
│   ┌────┐  ┌───────────────┐  ┌────┐          │
│   │pfx │  │     label     │  │sfx │          │
│   │icon│  │   subText     │  │icon│          │
│   └────┘  └───────────────┘  └────┘          │
│    ↑ iconSpacing        iconSpacing ↑        │
└──────────────────────────────────────────────┘
      contentPadding (h × v)
```

Label and subText stack in a `Column` with `Alignment.CenterHorizontally`; the icons sit outside it in a `Row`.

## Variants

| Variant | Background | Border | Indication | Role |
|---|---|---|---|---|
| **Solid** (default) | `button.primaryBackground` → `theme.v500` | 0 dp | `ripple()`, clipped to shape | primary |
| **Outline** | `button.secondaryBackground` → **`Transparent`** | 1 dp, `button.secondaryBorder` → `theme.v500` | `ripple()`, clipped | secondary |
| **Text** | `button.ghostBackground` → **`Transparent`** | — | **`null`** | tertiary / ghost |
| **Underline** | as Text | — | `null` | link |

`Underline(dotSize, gapSize, strokeWidth, color)` renders as `SushiTextButton` with a `SushiTextDecoration.Underline` applied to the label — so the underline can be dotted, custom-width and independently coloured.

`SOURCE` — Outline's and Text's transparent backgrounds carry source comments (`// ctodo: revert to themeColorScheme.v500 ?`), meaning the *intended* design had a tinted secondary fill. Current behaviour is transparent; document that if you port it.

## Sizes

| Size | Min height | Label | Icon | Icon gap | Content padding |
|---|---|---|---|---|---|
| Small | 25 dp | `regular200` 13 sp | 13 sp | `pico` 1 dp | `extra` 16 × `mini` 6 |
| **Medium** (default) | 32 dp | `regular300` 14 sp | 14 sp | `nano` 2 dp | `extra` 16 × `macro` 8 |
| Large | 48 dp | `regular400` 16 sp | **18 sp** | `micro` 4 dp | `extra` 16 × `macro` 8 |

Horizontal padding is a **constant 16 dp** across all sizes; only vertical padding and min-height change. `INFERRED` — buttons scale in height, not width, so a Small and a Large button with the same label are the same width and stay aligned in a mixed row.

## States

| State | Behaviour |
|---|---|
| default | `*Background` / `*Label` / `*Icon` |
| **pressed** | `*BackgroundPressed` / `*LabelPressed` / `*IconPressed`. **Instant swap, no animation.** Tracked by a local `isTapped` from a `pointerInput { awaitFirstDown / waitForUpOrCancellation }` loop. |
| **disabled** | `enabled == false` → `*BackgroundDisabled` / `*LabelDisabled` / `*IconDisabled`, and `clickable(enabled = false)` |
| hover · focused · selected · **loading** · error | **Not supported.** |

**There is no loading state.** Compose one:

```kotlin
SushiButton(props.copy(enabled = false)) { SushiLoader(SushiLoaderProps(), Modifier.size(20.dp)) }
```

Pressed goes **darker in light mode** (`v500` → `v600`) and **lighter in dark mode** (`v500` → `v200`). Correct, and easy to get wrong in a port.

## Visual tokens

| Slot | Token |
|---|---|
| Shape | `RoundedCornerShape(8.dp)` — `SushiButtonDefaults.shape` |
| Colours | `SushiTheme.colors.button.*` (40 roles: variant × slot × state) |
| Typography | `regular200/300/400` by size |
| Subtext | **0.75 × the button's own font size**, same weight — the only ratio-derived style in Sushi |
| Arrangement | `Arrangement.Center` horizontal, `Alignment.CenterVertically` |

Solid buttons keep a **white** label in every state including disabled — the disabled cue is the grey *background*, never the label.

## Behavioural rules

1. **Intrinsic sizing.** `SushiButton` wraps itself in `width(IntrinsicSize.Max).height(IntrinsicSize.Max)` — it hugs its content unless the caller constrains it with a modifier.
2. **Minimum interactive size is disabled.** `ButtonImpl` provides `LocalMinimumInteractiveComponentSize = 0.dp`.
3. **Gradients are supported.** If `props.color` is a `BrushSpec`, the container colour becomes `Transparent` and the brush is drawn as a background.
4. **Icons inherit the label colour** unless they set their own — so an icon turns white on Solid, brand-coloured on Outline, grey when disabled, with no caller involvement.
5. **Icon size follows `fontType`.** If the caller supplies `props.fontType`, the icon size becomes that style's `fontSize` rather than the per-size lookup.
6. **`content` slot.** `content: @Composable SushiButtonContentScope.() -> Unit` exposes `isTapped: State<Boolean>`, so custom content can react to press.
7. **`markdown = true`** routes the label through `MarkdownParser`.

## Accessibility

| | |
|---|---|
| Semantics | `Modifier.semantics { role = Role.Button }` on all four variants |
| Gaps | No 48 dp minimum target (Small 25, Medium 32) · no `onClickLabel` in `Props` · no loading/busy announcement · disabled conveys only through `clickable(enabled = false)` |

## Composition

- `SushiAlertDialog` renders `positiveButton` / `negativeButton` / `neutralButton` as `SushiButtonType.Text`.
- Bottom-sheet footers use a Large Solid button.
- Loading buttons, split buttons and button groups are caller compositions.

## Flutter translation

```
SushiButtonType (sealed) ──▶ Dart enum + a sealed class for Underline's parameters
Four internal composables ─▶ ONE widget with a type switch. Do not create four widget classes.
props.enabled == false ────▶ onPressed: null  AND  disabled token colours
isTapped pointerInput ─────▶ StatefulWidget + Listener(onPointerDown/Up/Cancel)
ripple() ──────────────────▶ InkWell(customBorder: RoundedRectangleBorder(...))
indication = null ─────────▶ GestureDetector (no Material ink)
IntrinsicSize.Max ─────────▶ let the Row hug; ConstrainedBox(minHeight: …)
BrushSpec background ──────▶ BoxDecoration(gradient: …)
content slot ──────────────▶ a builder: Widget Function(BuildContext, bool isPressed)
```

**Do not** use `MaterialStateProperty` colour resolution. Sushi's press states are **discrete token swaps**, not interpolations, and `MaterialStateProperty` will tempt you into animating them.

**Do** wrap the whole thing so the gesture area is ≥ 48 dp even when the visual is 25 dp.

---

# SushiStepper

## Overview

| | |
|---|---|
| **Name** | `SushiStepper` |
| **Category** | Action |
| **Layer** | Component |
| **Purpose** | Quantity control: add an item, then increment/decrement it. |
| **Source** | `components/stepper/` — `SushiStepper.kt`, `SushiStepperProps.kt`, `StepperDefaults.kt`, `SushiStepperSize.kt`, `SushiStepperColorConfig.kt` |
| **Typical use** | Add-to-cart on a dish row, quantity in a cart line, quantity on a dish image overlay |
| **Anti-use** | A numeric text input (use `SushiTextField`) · a binary add/remove (use `SushiButton`) |
| **Related** | `SushiButton`, `SushiIcon`, `SushiCard` |

**This is the single most commerce-specific component in Sushi**, and the one whose behaviour is least obvious from its name.

## Anatomy

```
┌───────────────────────────────────────┐   fixed width × height
│   ⊖        ┌────────────┐        ⊕    │
│  minus     │ ADD  or  n │       plus  │   ← count animates in/out vertically
│  icon      └────────────┘       icon  │
└───────────────────────────────────────┘
   border 0.7 dp · fill · rounded 6/8 dp
```

## Variants (state-driven, not caller-chosen)

| Variant | Trigger | Background | Text / icons | Border |
|---|---|---|---|---|
| **enabledZero** | `count == 0` | `stepper.secondaryBackground` → `theme.v050` | `stepper.primaryBackground` → `theme.v500` | `theme.v500` |
| **enabledNonZero** | `count > 0` | `stepper.primaryBackground` → `theme.v500` | **white** | `theme.v500` |
| **disabled** | `stepperEnabledState == false` | `grey.v100` | text `grey.v500`, icons `grey.v400` | `grey.v300` |
| **at maxCount** | `count == maxCount` | as non-zero | plus icon uses `maxCountPositiveActionButtonColor` | — |

The zero state reads as an **"ADD" button**; the non-zero state reads as a **filled counter**. Same component, two visual identities.

## Sizes

| Size | W × H | Text | Text dp | Icon | Radius |
|---|---|---|---|---|---|
| Small | 72 × 26 | `SemiBold300` | 13 | `Size100` | 6 |
| SmallV2 | 82 × 30 | `SemiBold400` | 15 | `Size100` | 8 |
| Medium | 90 × 32 | `SemiBold400` | 15 | `Size100` | 8 |
| **Normal** (default) | 120 × 40 | `Bold600` | 19 | `Size300` | 8 |
| Large | 104 × 48 | `SemiBold600` | 19 | `Size500` | 8 |

Fixed width **and** height — the only component in Sushi with a hard-coded footprint. Note `Normal` is wider than `Large` while `Large` is taller: `Large` is the touch-optimised variant (48 dp), `Normal` the label-optimised one.

## States

`zero/ADD` · `counting` · `at maxCount` · `disabled` (with an optional `disabledMessage`).

## Visual tokens

| Slot | Token |
|---|---|
| Colours | `SushiTheme.colors.stepper.*` (17 roles), overridable wholesale via `SushiStepperColorConfig` |
| Border width | **0.7 dp** |
| Shape | `RoundedCornerShape(spacing.mini)` at Small, `RoundedCornerShape(spacing.macro)` otherwise |
| Content padding | `spacing.micro` (4 dp) horizontal |
| Default label | `"ADD"` |

## Behavioural rules

1. **At count 0, tapping the *decrement* slot calls `onIncrement`.** The entire control acts as an ADD button until the count is non-zero. This is the single most important behaviour to replicate.
2. `onIncrementFail` fires when incrementing past `maxCount`.
3. `onDisabledClick` fires only when `count != 0` — tapping a disabled stepper that is already at zero does nothing.
4. **Direction-aware animation.** `AnimatedContent` compares the new count to the old: incrementing slides the number **up**, decrementing slides it **down**. Both combine `slideInVertically`/`slideOutVertically` with `fadeIn`/`fadeOut` under `SizeTransform(clip = false)`.
5. The container width animates via `Modifier.animateContentSize` as the label swaps between "ADD" and a number.

## Accessibility

**None.** No role, no value, no increase/decrease actions, no announcements. Small (26 dp) and Normal (40 dp) are below any target guideline.

`RECOMMENDED` — a port must add:
```dart
Semantics(
  value: '$count', increasedValue: '${count + 1}', decreasedValue: '${count - 1}',
  onIncrease: onIncrement, onDecrease: onDecrement, ...
)
```

## Composition

Placed at the trailing edge of a dish row, or overlaid on the bottom-right of a dish image. Pairs with `SushiTag` for "Bestseller" and with `SushiText` for price. See [../patterns/food-commerce.md](../patterns/food-commerce.md).

## Flutter translation

```
StepperDefaults.stepperDimensions ──▶ const Map<SushiStepperSize, Size>
SushiStepperColorConfig ───────────▶ an immutable config class with the same four factories
                                     (defaults / disabled / enabledNonZero / enabledZero)
AnimatedContent + direction ───────▶ AnimatedSwitcher with a transitionBuilder that picks
                                     the slide direction by comparing old and new counts
                                     (keep the old value in State to compare)
animateContentSize ────────────────▶ AnimatedSize
zero-tap-increments ───────────────▶ replicate exactly; it is the product behaviour
```
