# Overlays — SushiAlertDialog, SushiBottomSheet, SushiDropDown, SushiTooltip

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

## The overlay model `INFERRED`

Sushi's four overlays separate along two axes:

| | **Modal** (blocks) | **Non-modal** (dismisses on outside interaction) |
|---|---|---|
| **Anchored to a target** | — | `SushiTooltip`, `SushiDropDown` |
| **Anchored to the screen** | `SushiAlertDialog`, `SushiBottomSheet` | — |

Modality is expressed by the platform **scrim**, not by elevation — Sushi's whole elevation vocabulary is 0 and 3 dp. See [../foundations/elevation.md §4](../foundations/elevation.md).

Both non-modal overlays use `surface.inverse` (tooltip) or `surface.primary` (dropdown); both modals use `surface.primary`. `INFERRED` — an inverse tooltip reads as "system speaking to you"; a primary-surface dropdown reads as "an extension of the page".

---

# SushiAlertDialog

## Overview

| | |
|---|---|
| **Purpose** | Modal decision point. |
| **Source** | `components/dialogs/SushiAlertDialog.kt`, `SushiAlertDialogProps.kt` |
| **Typical use** | Destructive confirmation, "Change address? Your cart will be cleared", cancellation flows |
| **Anti-use** | Anything non-blocking (use `SushiSnackbar`) · a long option list (use `SushiBottomSheet`) |

## Anatomy

```
    ░░░░░░ scrim ░░░░░░
   ┌────────────────────┐
   │      [image]       │
   │       title        │
   │      subtitle      │
   ├────────────────────┤   ← 0.5 dp border.moderate
   │  positiveButton    │
   ├────────────────────┤
   │  negativeButton    │
   ├────────────────────┤
   │  neutralButton     │
   └────────────────────┘
```

## Variants

| `alignment` | Layout |
|---|---|
| `Vertical` | buttons stacked, each full width, separated by hairlines |
| `Horizontal` | buttons side by side at the bottom, separated by a vertical hairline |

`INFERRED` — buttons are separated by **0.5 dp hairlines rather than spacing**, which gives the dialog a list-like, iOS-flavoured treatment rather than Material's spaced text buttons. Distinctive and worth preserving.

## Visual tokens

| Slot | Token |
|---|---|
| Container | `surface.primary` |
| Shape | `RoundedCornerShape(spacing.base = 12.dp)` |
| Buttons | rendered as `SushiButtonType.Text` |
| Dividers | 0.5 dp, `border.moderate` |
| Internal padding | `spacing.base` (12 dp) between sections |

## Behavioural rules

`dismissOnBackPress` and `dismissOnClickOutside` are **independent booleans**, so you can build a dialog that closes on back but not on outside-tap (or vice versa).

## Accessibility

Inherits Compose `Dialog` focus trapping. **Gap:** no explicit title/description semantics wiring, and no focus restoration on dismiss.

## Flutter translation

```dart
showDialog(
  context: context,
  barrierDismissible: props.dismissOnClickOutside ?? true,
  builder: (_) => PopScope(
    canPop: props.dismissOnBackPress ?? true,
    child: Dialog(shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)), ...),
  ),
);
```
Use a plain `Dialog` with a custom body — **not** `AlertDialog`, whose padding, typography and button layout are Material's.

---

# SushiBottomSheet

## Overview

| | |
|---|---|
| **Purpose** | Modal sheet from the bottom edge, for secondary flows and option lists. |
| **Source** | `components/bottomsheet/SushiBottomSheet.kt`, `SushiBottomSheetProps.kt` |
| **Typical use** | Filter panel, dish customisation, address picker, payment-method selection |
| **Underlying** | Material 3 `ModalBottomSheet` |

## Anatomy

```
    ░░░░░░ scrim ░░░░░░
   ╭────────────────────╮   ← top corners r28, bottom square
   │        ▬▬▬         │   ← drag handle (BottomSheetDefaults.DragHandle)
   │      content       │
   │  ─────────────     │   ← 0.5 dp border.moderate between sections
   │      content       │
   └────────────────────┘   ← meets the screen edge
```

## Variants

with drag handle (default) · without (`dragHandle = null`).

## Visual tokens

| Slot | Token |
|---|---|
| Shape | `RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp)` |
| Container | `surface.primary` |
| Content colour | `text.primary` |
| Tonal elevation | **0 dp** — opts out of Material 3's surface tint |
| Section gap | `spacing.base` (12 dp) |
| Section divider | 0.5 dp, `border.moderate` |
| Grabber height | `spacing.base` (12 dp) |

**28 dp is the largest radius in the system** — the sheet meets the device edge, so it needs a radius big enough to read against a full-bleed background.

## States

`hidden` · `partially expanded` · `expanded` — the Material 3 sheet state machine, which Sushi does not override.

## Behavioural rules

Sushi overrides shape and colours only. The animation, the sheet state machine and `ModalBottomSheetProperties` (scrim, dismissibility) all pass through to Material 3.

## Flutter translation

```dart
showModalBottomSheet(
  context: context,
  isScrollControlled: true,
  backgroundColor: tokens.surfacePrimary,
  shape: const RoundedRectangleBorder(
    borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
  ),
  builder: …,
);
```
Make the drag handle an **optional slot**, as Sushi does.

---

# SushiDropDown

## Overview

| | |
|---|---|
| **Purpose** | Anchored menu of text / checkbox / radio options. |
| **Source** | `components/dropdown/SushiDropDown.kt`, `SushiDropDownProps.kt` |
| **Typical use** | Sort menu, per-row overflow actions, single- or multi-select filters |
| **Anti-use** | A long list (use `SushiBottomSheet`) · a form field (Sushi has no select input) |

## Anatomy

```
        [anchor]
        ┌──────────────────┐
        │ ☐  Pure Veg      │   ← CheckBoxItem
        │ ☐  Non-Veg       │
        │ ◉  Rating        │   ← RadioButtonItem
        │    Clear all     │   ← TextItem
        └──────────────────┘
          r4 · shadow 3 dp · padding 10 dp
```

## Item variants

A sealed `DropDownItem`:

| Item | Payload |
|---|---|
| `TextItem(SushiTextProps)` | a plain action |
| `CheckBoxItem(SushiCheckBoxProps)` | multi-select |
| `RadioButtonItem(SushiRadioButtonProps)` | single-select |

## Visual tokens

| Slot | Value |
|---|---|
| Shape | `RoundedCornerShape(4.dp)` — the tightest radius in the system |
| Container | `surface.primary` |
| Shadow elevation | 3 dp |
| Tonal elevation | 0 dp |
| Item horizontal padding | 10 dp (hard-coded) |

## Behavioural rules

1. **One event stream.** `DropDownEvent` is a sealed type with `OnTextItemClicked`, `OnCheckChanged` and `OnRadioButtonCheckChanged`. The caller owns selection state; the dropdown is fully controlled.
2. `items` is a `kotlinx.collections.immutable.ImmutableList`, so the props class stays genuinely `@Immutable`.

> **`SOURCE` bug.** `SushiDropDown.kt` resolves the shadow as
> ```kotlin
> val shadowElevation = props.tonalElevation ?: 3.dp   // reads tonalElevation, not shadowElevation
> ```
> so `props.shadowElevation` has **no effect**. Do not replicate.

## Accessibility

No menu / menuitem role. Items inherit whatever semantics their inner control has — meaning `CheckBoxItem` inherits the checkbox's missing state announcement.

## Flutter translation

```dart
// Custom overlay via CompositedTransformTarget/Follower + OverlayEntry,
// or showMenu() with a themed shape.
sealed class SushiDropDownItem { }
class TextItem extends SushiDropDownItem { … }
// Emit a single event, mirroring Sushi — it keeps the caller's state handling uniform.
```
Add `Semantics(container: true)` with menu roles — an improvement over Sushi.

---

# SushiTooltip

## Overview

| | |
|---|---|
| **Purpose** | Contextual hint anchored to a target, with a pointer caret. |
| **Source** | `components/tooltip/` — `SushiTooltip.kt`, `SushiTooltipProps.kt`, `SushiTooltipDefaults.kt`, `base/BaseSushiTooltip.kt`, plus `shapes/tooltip/TooltipShape.kt` |
| **Typical use** | An info icon next to a fee line, a price breakdown, a rating explanation, first-run coach marks |

## Anatomy

```
   ┌────────────────────────────┐
   │ [img]  text          [img] │
   └───────────▽────────────────┘
               ↑ caret 16 × 8 dp
        4 dp gap to the anchor
```

## Variants

with caret (default) · caret-less (`SushiTooltipDefaults.noCaretShape`) · bordered.

## Visual tokens

| Slot | Value |
|---|---|
| Container | `surface.inverse` — `Black` light / `Slate050` dark |
| Shape | `RoundedCornerShape(12.dp)` |
| Shadow elevation | 3 dp |
| Caret | 16 × 8 dp (`SushiTooltipDefaults.caretSize`) |
| Max width | **80 % of the container width** |
| Anchor gap | 4 dp |
| Content padding | `PaddingValues(4.dp)` |

## Behavioural rules

1. **Container and caret are one `Path`.** `TooltipShape` emits both as a single outline, which is what makes a *continuous border around a bordered tooltip* possible. With a separate caret you get a seam.
2. Positioning uses `TooltipPositionProviderImpl` + Material 3's `TooltipAnchorPosition`; the caret follows the chosen side.
3. **Two separate caret mechanisms exist** with different defaults: `SushiTooltipDefaults.caretSize` (16 × 8) used by the Material-3 path, and `TooltipShape`'s own `pointerWidth`/`pointerHeight` (24 × 12). Do not conflate them.
4. `TooltipShape.pointerBias` (0 = start, 0.5 = centre, 1 = end) positions the caret along the edge — necessary when the anchor is near a screen edge and the tooltip has been shifted.

## Accessibility

None. Tooltips are not announced, and there is no documented long-press-to-reveal contract.

## Flutter translation

```dart
CompositedTransformTarget(link: link, child: anchor)
// + OverlayEntry with CompositedTransformFollower
// The caret MUST be part of the ShapeBorder path, not a separate widget,
// or a bordered tooltip will show a seam.
class SushiTooltipShape extends ShapeBorder { … }   // container + pointer in one Path
```
Do not use Flutter's `Tooltip` — it has no caret and its own Material styling.
